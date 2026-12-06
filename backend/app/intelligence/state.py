"""Typed LangGraph state for the intelligence pipeline.

Each node reads from and writes to this state. Fields are Optional to
represent "not yet computed" or "not applicable" states.
"""

from typing import Any, Dict, List, Optional, TypedDict

from app.intelligence.schemas import (
    ApplicantProfileOutput,
    IntentClassificationOutput,
    LeadScoringOutput,
    QualityValidationOutput,
    ResponseDraftOutput,
)


class GraphState(TypedDict, total=False):
    """State flowing through the 9-node LangGraph workflow.

    Nodes:
    1. input_validation
    2. context_preparation
    3. applicant_profile_extraction
    4. intent_classification
    5. lead_scoring
    6. qualification_decision
    7. response_generation
    8. quality_validation
    9. persistence
    """

    # --- Input (node 1) ---
    reddit_post_id: str
    subreddit: str
    title: str
    body: str
    permalink: str
    score: int
    num_comments: int
    created_at_post: str
    collected_at: str

    # --- Validation (node 1) ---
    is_valid: bool
    validation_error: Optional[str]

    # --- Context (node 2) ---
    normalized_text: str
    context_summary: Optional[str]

    # --- Extraction (node 3) ---
    applicant_profile: Optional[ApplicantProfileOutput]
    extraction_error: Optional[str]

    # --- Classification (node 4) ---
    intent_classification: Optional[IntentClassificationOutput]

    # --- Scoring (node 5) ---
    lead_scoring: Optional[LeadScoringOutput]

    # --- Qualification decision (node 6) ---
    qualification_decision: str  # qualified / low_intent / irrelevant / failed
    should_persist: bool
    should_draft: bool

    # --- Response generation (node 7) ---
    response_draft: Optional[ResponseDraftOutput]
    generation_error: Optional[str]

    # --- Quality validation (node 8) ---
    quality_validation: Optional[QualityValidationOutput]
    quality_retries: int
    quality_passed: bool

    # --- Persistence (node 9) ---
    persisted: bool
    persistence_error: Optional[str]

    # --- Control flow ---
    retry_count: int
    max_retries: int
    error_message: Optional[str]
    skip_reason: Optional[str]


def initial_state(reddit_post: Dict[str, Any]) -> GraphState:
    """Build the initial graph state from a Reddit post dict."""
    return GraphState(
        reddit_post_id=reddit_post["reddit_post_id"],
        subreddit=reddit_post["subreddit"],
        title=reddit_post["title"],
        body=reddit_post.get("body", ""),
        permalink=reddit_post.get("permalink", ""),
        score=int(reddit_post.get("score", 0)),
        num_comments=int(reddit_post.get("num_comments", 0)),
        created_at_post=str(reddit_post.get("created_at_post", "")),
        collected_at=str(reddit_post.get("collected_at", "")),
        is_valid=False,
        validation_error=None,
        normalized_text="",
        context_summary=None,
        applicant_profile=None,
        extraction_error=None,
        intent_classification=None,
        lead_scoring=None,
        qualification_decision="",
        should_persist=False,
        should_draft=False,
        response_draft=None,
        generation_error=None,
        quality_validation=None,
        quality_retries=0,
        quality_passed=False,
        persisted=False,
        persistence_error=None,
        retry_count=0,
        max_retries=2,
        error_message=None,
        skip_reason=None,
    )


__all__ = ["GraphState", "initial_state"]
