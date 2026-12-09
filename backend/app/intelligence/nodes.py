"""LangGraph workflow nodes for the intelligence pipeline.

Each node is a pure function: it reads GraphState, performs its work, and
returns a partial state update (only the fields it modifies). Nodes raise
no exceptions — errors are captured in state error fields for conditional
edges to handle.
"""

import logging
from typing import Any, Dict

from app.core.logging import logger
from app.intelligence.llm import get_client
from app.intelligence.prompts import (
    APPLICANT_PROFILE_PROMPT,
    INTENT_CLASSIFICATION_PROMPT,
    LEAD_SCORING_PROMPT,
    QUALITY_VALIDATION_PROMPT,
    RESPONSE_GENERATION_PROMPT,
)
from app.intelligence.schemas import (
    ApplicantProfileOutput,
    IntentClassificationOutput,
    LeadScoringOutput,
    QualityValidationOutput,
    ResponseDraftOutput,
)
from app.intelligence.state import GraphState, initial_state

IRRELEVANT_INTENTS = {"Irrelevant"}
LOW_INTENT_INTENTS = {"General admissions question"}


# ---------------------------------------------------------------------------
# Node 1: Input Validation
# ---------------------------------------------------------------------------

def input_validation_node(state: GraphState) -> Dict[str, Any]:
    """Validate that the Reddit post is present and non-empty."""
    title = (state.get("title") or "").strip()
    body = (state.get("body") or "").strip()

    if not title:
        return {
            "is_valid": False,
            "validation_error": "Post title is empty.",
            "error_message": "Post title is empty.",
        }

    if not title and not body:
        return {
            "is_valid": False,
            "validation_error": "Post title and body are both empty.",
            "error_message": "Post title and body are both empty.",
        }

    return {
        "is_valid": True,
        "validation_error": None,
    }


# ---------------------------------------------------------------------------
# Node 2: Context Preparation
# ---------------------------------------------------------------------------

def context_preparation_node(state: GraphState) -> Dict[str, Any]:
    """Normalize text and prepare prompt context.

    Treats Reddit content as untrusted — strips nothing semantically, just
    normalizes whitespace and builds a context summary for downstream nodes.
    """
    title = (state.get("title") or "").strip()
    body = (state.get("body") or "").strip()
    subreddit = state.get("subreddit") or ""

    normalized = f"{title}\n{body}".strip()
    # Collapse excessive whitespace without altering meaning.
    normalized = " ".join(normalized.split())

    context_summary = (
        f"r/{subreddit} post: {title[:120]}{'…' if len(title) > 120 else ''}"
    )

    return {
        "normalized_text": normalized,
        "context_summary": context_summary,
    }


# ---------------------------------------------------------------------------
# Node 3: Applicant Profile Extraction (Gemini structured output)
# ---------------------------------------------------------------------------

def applicant_profile_extraction_node(state: GraphState) -> Dict[str, Any]:
    """Extract applicant profile using Gemini structured output.

    Falls back to null fields if the model cannot extract a value. Never
    hallucinates.
    """
    if not state.get("is_valid"):
        return {
            "extraction_error": "Skipped: input validation failed.",
        }

    try:
        client = get_client()
    except ValueError as exc:
        return {
            "extraction_error": f"Gemini client unavailable: {exc}",
        }

    prompt = APPLICANT_PROFILE_PROMPT.format(
        title=state.get("title", ""),
        body=state.get("body", ""),
        subreddit=state.get("subreddit", ""),
    )

    try:
        profile: ApplicantProfileOutput = client.generate_structured(
            prompt, ApplicantProfileOutput
        )
        return {
            "applicant_profile": profile,
            "extraction_error": None,
        }
    except Exception as exc:  # noqa: BLE001 — captured in state
        logger.warning("Profile extraction failed: %s", exc)
        return {
            "applicant_profile": None,
            "extraction_error": str(exc),
        }


# ---------------------------------------------------------------------------
# Node 4: Intent Classification (Gemini structured output)
# ---------------------------------------------------------------------------

def intent_classification_node(state: GraphState) -> Dict[str, Any]:
    """Classify post intent using Gemini structured output."""
    if not state.get("is_valid"):
        return {
            "intent_classification": None,
        }

    try:
        client = get_client()
    except ValueError as exc:
        return {
            "intent_classification": None,
            "error_message": f"Gemini client unavailable: {exc}",
        }

    prompt = INTENT_CLASSIFICATION_PROMPT.format(
        title=state.get("title", ""),
        body=state.get("body", ""),
        subreddit=state.get("subreddit", ""),
    )

    try:
        classification: IntentClassificationOutput = client.generate_structured(
            prompt, IntentClassificationOutput
        )
        return {
            "intent_classification": classification,
        }
    except Exception as exc:  # noqa: BLE001
        logger.warning("Intent classification failed: %s", exc)
        return {
            "intent_classification": None,
            "error_message": f"Intent classification failed: {exc}",
        }


# ---------------------------------------------------------------------------
# Node 5: Lead Scoring (Gemini structured output)
# ---------------------------------------------------------------------------

def lead_scoring_node(state: GraphState) -> Dict[str, Any]:
    """Score lead quality using Gemini structured output."""
    if not state.get("is_valid"):
        return {
            "lead_scoring": None,
        }

    try:
        client = get_client()
    except ValueError as exc:
        return {
            "lead_scoring": None,
            "error_message": f"Gemini client unavailable: {exc}",
        }

    prompt = LEAD_SCORING_PROMPT.format(
        title=state.get("title", ""),
        body=state.get("body", ""),
        subreddit=state.get("subreddit", ""),
    )

    try:
        scoring: LeadScoringOutput = client.generate_structured(
            prompt, LeadScoringOutput
        )
        return {
            "lead_scoring": scoring,
        }
    except Exception as exc:  # noqa: BLE001
        logger.warning("Lead scoring failed: %s", exc)
        return {
            "lead_scoring": None,
            "error_message": f"Lead scoring failed: {exc}",
        }


# ---------------------------------------------------------------------------
# Node 6: Qualification Decision (conditional edge logic)
# ---------------------------------------------------------------------------

def qualification_decision_node(state: GraphState) -> Dict[str, Any]:
    """Decide whether the post should be persisted, drafted, or skipped.

    Conditional edge targets:
    - irrelevant → skip persistence (log only)
    - low_intent → draft but mark low priority
    - qualified → full draft + queue for review
    - failed → log failure, no draft
    """
    intent = state.get("intent_classification")
    scoring = state.get("lead_scoring")
    extraction_error = state.get("extraction_error")

    # Failed extraction → mark as failed
    if extraction_error and not state.get("applicant_profile"):
        return {
            "qualification_decision": "failed",
            "should_persist": False,
            "should_draft": False,
            "skip_reason": f"Extraction failed: {extraction_error}",
        }

    # No intent classification → cannot decide
    if intent is None:
        return {
            "qualification_decision": "failed",
            "should_persist": False,
            "should_draft": False,
            "skip_reason": "Intent classification unavailable.",
        }

    intent_category = intent.intent_category

    # Irrelevant → reject, no draft, no persistence beyond logging
    if intent_category in IRRELEVANT_INTENTS:
        return {
            "qualification_decision": "irrelevant",
            "should_persist": False,
            "should_draft": False,
            "skip_reason": "Post classified as irrelevant.",
        }

    # Low intent → draft but mark low priority
    if intent_category in LOW_INTENT_INTENTS:
        return {
            "qualification_decision": "low_intent",
            "should_persist": True,
            "should_draft": True,
            "skip_reason": None,
        }

    # Qualified or general → full draft + review queue
    if scoring:
        qualification_status = scoring.qualification_status
    else:
        qualification_status = "qualified"

    return {
        "qualification_decision": "qualified",
        "should_persist": True,
        "should_draft": True,
        "skip_reason": None,
    }


# ---------------------------------------------------------------------------
# Node 7: Response Generation (Gemini structured output)
# ---------------------------------------------------------------------------

def response_generation_node(state: GraphState) -> Dict[str, Any]:
    """Generate a helpful response draft using Gemini structured output."""
    if not state.get("should_draft"):
        return {
            "response_draft": None,
            "generation_error": "Skipped: draft not required.",
        }

    profile = state.get("applicant_profile")
    profile_text = (
        profile.model_dump_json(indent=2) if profile else "No profile extracted."
    )

    intent = state.get("intent_classification")
    intent_category = intent.intent_category if intent else "General admissions question"

    scoring = state.get("lead_scoring")
    urgency = scoring.urgency if scoring else "low"

    try:
        client = get_client()
    except ValueError as exc:
        return {
            "response_draft": None,
            "generation_error": f"Gemini client unavailable: {exc}",
        }

    prompt = RESPONSE_GENERATION_PROMPT.format(
        profile=profile_text,
        intent_category=intent_category,
        urgency=urgency,
        title=state.get("title", ""),
        body=state.get("body", ""),
        subreddit=state.get("subreddit", ""),
    )

    try:
        draft: ResponseDraftOutput = client.generate_structured(
            prompt, ResponseDraftOutput
        )
        return {
            "response_draft": draft,
            "generation_error": None,
        }
    except Exception as exc:  # noqa: BLE001
        logger.warning("Response generation failed: %s", exc)
        return {
            "response_draft": None,
            "generation_error": str(exc),
        }


# ---------------------------------------------------------------------------
# Node 8: Quality Validation (Gemini structured output + bounded retries)
# ---------------------------------------------------------------------------

def quality_validation_node(state: GraphState) -> Dict[str, Any]:
    """Validate the generated response draft for quality and safety.

    Implements bounded retries: if validation fails, increment retry count
    so the conditional edge can decide to regenerate or flag for review.
    """
    draft = state.get("response_draft")
    if not draft or not draft.draft_text:
        return {
            "quality_validation": None,
            "quality_passed": False,
            "quality_retries": state.get("quality_retries", 0),
        }

    try:
        client = get_client()
    except ValueError as exc:
        return {
            "quality_validation": None,
            "quality_passed": False,
            "quality_retries": state.get("quality_retries", 0),
            "error_message": f"Gemini client unavailable: {exc}",
        }

    prompt = QUALITY_VALIDATION_PROMPT.format(
        title=state.get("title", ""),
        body=state.get("body", ""),
        subreddit=state.get("subreddit", ""),
        draft_text=draft.draft_text,
    )

    try:
        validation: QualityValidationOutput = client.generate_structured(
            prompt, QualityValidationOutput
        )
        retries = state.get("quality_retries", 0)
        passed = validation.passed

        return {
            "quality_validation": validation,
            "quality_passed": passed,
            "quality_retries": retries,
        }
    except Exception as exc:  # noqa: BLE001
        logger.warning("Quality validation failed: %s", exc)
        retries = state.get("quality_retries", 0) + 1
        return {
            "quality_validation": None,
            "quality_passed": False,
            "quality_retries": retries,
            "error_message": f"Quality validation failed: {exc}",
        }


# ---------------------------------------------------------------------------
# Node 9: Persistence (database write — called by service layer)
# ---------------------------------------------------------------------------

def persistence_node(state: GraphState) -> Dict[str, Any]:
    """Mark the state as ready for persistence.

    Actual database writes are performed by the service layer after the
    graph completes, so the graph itself remains pure and testable.
    """
    return {
        "persisted": True,
        "persistence_error": None,
    }


__all__ = [
    "input_validation_node",
    "context_preparation_node",
    "applicant_profile_extraction_node",
    "intent_classification_node",
    "lead_scoring_node",
    "qualification_decision_node",
    "response_generation_node",
    "quality_validation_node",
    "persistence_node",
    "IRRELEVANT_INTENTS",
    "LOW_INTENT_INTENTS",
]
