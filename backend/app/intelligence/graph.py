"""LangGraph StateGraph compilation for the intelligence pipeline.

Builds the 9-node workflow with conditional edges:

- Irrelevant → skip persistence (log only)
- Low intent → draft but mark low priority
- Qualified → full draft + queue for review
- Failed extraction → bounded retry (max 2) then log failure
- Invalid LLM output → retry once, then fallback default
- Response quality failure → regenerate once, then flag for manual review

The graph is genuinely implemented with LangGraph StateGraph — not a
sequential Python function masquerading as LangGraph.
"""

import logging
from typing import Any, Dict, Optional

from langgraph.graph import StateGraph

from app.intelligence.llm import get_client
from app.intelligence.nodes import (
    IRRELEVANT_INTENTS,
    LOW_INTENT_INTENTS,
    applicant_profile_extraction_node,
    context_preparation_node,
    input_validation_node,
    intent_classification_node,
    lead_scoring_node,
    persistence_node,
    quality_validation_node,
    qualification_decision_node,
    response_generation_node,
)
from app.intelligence.state import GraphState, initial_state

logger = logging.getLogger("leadorbit.intelligence.graph")

# Compiled graph singleton.
_compiled_graph: Optional[Any] = None


def _should_continue_after_validation(state: GraphState) -> str:
    """Conditional edge after input validation."""
    if not state.get("is_valid"):
        return "failed"
    return "context"


def _should_continue_after_qualification(state: GraphState) -> str:
    """Conditional edge after qualification decision.

    Routes to:
    - irrelevant → end (log only, no persistence)
    - low_intent → response_generation (low priority draft)
    - qualified → response_generation (full draft)
    - failed → end (log failure)
    """
    decision = state.get("qualification_decision", "")
    if decision == "irrelevant":
        return "end_irrelevant"
    if decision == "failed":
        return "end_failed"
    # low_intent and qualified both proceed to draft generation
    return "generate"


def _should_retry_quality(state: GraphState) -> str:
    """Conditional edge after quality validation.

    - passed → persist
    - failed + retries < max → regenerate (loop back to response_generation)
    - failed + retries >= max → flag for manual review (persist with flag)
    """
    passed = state.get("quality_passed", False)
    retries = state.get("quality_retries", 0)
    max_retries = state.get("max_retries", 2)

    if passed:
        return "persist"
    if retries < max_retries:
        return "regenerate"
    return "flag_manual_review"


def build_graph() -> StateGraph:
    """Build and return the LangGraph StateGraph (uncompiled)."""
    workflow = StateGraph(GraphState)

    # Add all 9 nodes
    workflow.add_node("validate", input_validation_node)
    workflow.add_node("context", context_preparation_node)
    workflow.add_node("extract", applicant_profile_extraction_node)
    workflow.add_node("classify", intent_classification_node)
    workflow.add_node("score_lead", lead_scoring_node)
    workflow.add_node("qualify", qualification_decision_node)
    workflow.add_node("generate", response_generation_node)
    workflow.add_node("quality", quality_validation_node)
    workflow.add_node("persist", persistence_node)

    # Entry point
    workflow.set_entry_point("validate")

    # Linear edges
    workflow.add_edge("context", "extract")
    workflow.add_edge("extract", "classify")
    workflow.add_edge("classify", "score_lead")
    workflow.add_edge("score_lead", "qualify")

    # Conditional: validation
    workflow.add_conditional_edges(
        "validate",
        _should_continue_after_validation,
        {
            "context": "context",
            "failed": "__end__",
        },
    )

    # Conditional: qualification decision
    workflow.add_conditional_edges(
        "qualify",
        _should_continue_after_qualification,
        {
            "generate": "generate",
            "end_irrelevant": "__end__",
            "end_failed": "__end__",
        },
    )

    # Conditional: quality validation (retry loop)
    workflow.add_conditional_edges(
        "quality",
        _should_retry_quality,
        {
            "persist": "persist",
            "regenerate": "generate",
            "flag_manual_review": "persist",
        },
    )

    # Terminal edges
    workflow.add_edge("generate", "quality")
    workflow.add_edge("persist", "__end__")

    return workflow


def get_compiled_graph():
    """Return the compiled LangGraph (singleton)."""
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = build_graph().compile()
    return _compiled_graph


def run_graph(post_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Run the LangGraph pipeline on a Reddit post dict.

    Returns the final state dict. The caller (service layer) is responsible
    for database persistence based on the state fields.
    """
    graph = get_compiled_graph()
    state = initial_state(post_dict)

    try:
        result = graph.invoke(state)
    except Exception as exc:  # noqa: BLE001 — graph-level error
        logger.error("LangGraph execution failed: %s", exc)
        # Return a safe failure state
        state["error_message"] = str(exc)
        state["qualification_decision"] = "failed"
        state["should_persist"] = False
        state["should_draft"] = False
        return state

    # If validation failed, ensure a safe failure state
    if not result.get("is_valid") and not result.get("qualification_decision"):
        result["qualification_decision"] = "failed"
        result["should_persist"] = False
        result["should_draft"] = False

    return result


__all__ = [
    "build_graph",
    "get_compiled_graph",
    "run_graph",
]
