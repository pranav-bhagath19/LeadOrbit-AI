"""Unit tests for individual LangGraph nodes and graph integration tests.

These tests run in demo mode (no Gemini credentials required) by
monkeypatching the Gemini client to return deterministic responses.
"""

from datetime import datetime, timezone
from typing import Any, Dict
from unittest.mock import MagicMock

import pytest

from app.intelligence.graph import build_graph, initial_state, run_graph
from app.intelligence.nodes import (
    applicant_profile_extraction_node,
    context_preparation_node,
    input_validation_node,
    intent_classification_node,
    lead_scoring_node,
    persistence_node,
    qualification_decision_node,
    quality_validation_node,
    response_generation_node,
)
from app.intelligence.schemas import (
    ApplicantProfileOutput,
    IntentClassificationOutput,
    LeadScoringOutput,
    QualityValidationOutput,
    ResponseDraftOutput,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_state(**overrides) -> Dict[str, Any]:
    base = initial_state({
        "reddit_post_id": "test_001",
        "subreddit": "gradadmissions",
        "title": "Profile evaluation for MS Computer Science Fall 2027",
        "body": "I have 8.7 CGPA, GRE 320, IELTS 7.5. Looking for MS CS in USA.",
        "permalink": "https://reddit.com/r/gradadmissions/comments/test_001/",
        "score": 20,
        "num_comments": 5,
        "created_at_post": datetime.now(timezone.utc).isoformat(),
        "collected_at": datetime.now(timezone.utc).isoformat(),
    })
    base.update(overrides)
    return base


# ---------------------------------------------------------------------------
# Node 1: input_validation_node
# ---------------------------------------------------------------------------

def test_input_validation_valid():
    state = _make_state(title="Valid title", body="Valid body")
    result = input_validation_node(state)
    assert result["is_valid"] is True
    assert result["validation_error"] is None


def test_input_validation_empty_title():
    state = _make_state(title="", body="Some body")
    result = input_validation_node(state)
    assert result["is_valid"] is False
    assert "title" in result["validation_error"].lower()


def test_input_validation_empty_both():
    state = _make_state(title="", body="")
    result = input_validation_node(state)
    assert result["is_valid"] is False


# ---------------------------------------------------------------------------
# Node 2: context_preparation_node
# ---------------------------------------------------------------------------

def test_context_preparation():
    state = _make_state(
        title="  Profile evaluation  ",
        body="  I have 8.7 CGPA.   ",
        subreddit="gradadmissions",
    )
    result = context_preparation_node(state)
    assert "Profile evaluation" in result["normalized_text"]
    assert "8.7 CGPA" in result["normalized_text"]
    assert "gradadmissions" in result["context_summary"]


# ---------------------------------------------------------------------------
# Node 6: qualification_decision_node
# ---------------------------------------------------------------------------

def test_qualification_irrelevant():
    state = _make_state(
        intent_classification=IntentClassificationOutput(
            intent_category="Irrelevant", confidence=0.9, reasoning="off topic"
        ),
    )
    result = qualification_decision_node(state)
    assert result["qualification_decision"] == "irrelevant"
    assert result["should_persist"] is False
    assert result["should_draft"] is False


def test_qualification_qualified():
    state = _make_state(
        intent_classification=IntentClassificationOutput(
            intent_category="Profile evaluation", confidence=0.9, reasoning="admissions query"
        ),
        lead_scoring=LeadScoringOutput(
            intent_score=8, relevance_score=0.9, confidence_score=0.85,
            urgency="high", qualification_status="qualified", explanation="strong intent",
        ),
    )
    result = qualification_decision_node(state)
    assert result["qualification_decision"] == "qualified"
    assert result["should_persist"] is True
    assert result["should_draft"] is True


def test_qualification_failed_extraction():
    state = _make_state(
        extraction_error="Gemini unavailable",
        applicant_profile=None,
    )
    result = qualification_decision_node(state)
    assert result["qualification_decision"] == "failed"
    assert result["should_persist"] is False


# ---------------------------------------------------------------------------
# Node 8: quality_validation_node
# ---------------------------------------------------------------------------

def test_quality_validation_pass(monkeypatch):
    """Quality validation passes when draft is good and client validates."""
    # Mock Gemini client to return passed validation
    mock_client = MagicMock()
    mock_client.generate_structured.return_value = QualityValidationOutput(
        passed=True, issues=[], recommended_action="approve",
    )
    monkeypatch.setattr("app.intelligence.nodes.get_client", lambda: mock_client)

    state = _make_state(
        response_draft=ResponseDraftOutput(
            draft_text="Helpful response text.",
            quality_score=0.9,
        ),
    )
    result = quality_validation_node(state)
    assert result["quality_passed"] is True


def test_quality_validation_no_draft():
    state = _make_state(response_draft=None)
    result = quality_validation_node(state)
    assert result["quality_passed"] is False


# ---------------------------------------------------------------------------
# Graph integration tests
# ---------------------------------------------------------------------------

def test_graph_builds():
    """The LangGraph StateGraph must build and compile."""
    graph = build_graph()
    compiled = graph.compile()
    assert compiled is not None


def test_initial_state_has_required_fields():
    state = initial_state({
        "reddit_post_id": "x",
        "subreddit": "y",
        "title": "t",
        "body": "b",
        "permalink": "p",
        "score": 1,
        "num_comments": 2,
        "created_at_post": "2026-01-01T00:00:00+00:00",
        "collected_at": "2026-01-01T00:00:00+00:00",
    })
    assert state["reddit_post_id"] == "x"
    assert state["is_valid"] is False
    assert state["quality_retries"] == 0
    assert state["max_retries"] == 2


def test_run_graph_invalid_input_returns_safe_state():
    """Running the graph on an invalid post should return a safe failure state."""
    result = run_graph({
        "reddit_post_id": "invalid_001",
        "subreddit": "test",
        "title": "",  # empty title -> validation fails
        "body": "",
        "permalink": "",
        "score": 0,
        "num_comments": 0,
        "created_at_post": datetime.now(timezone.utc).isoformat(),
        "collected_at": datetime.now(timezone.utc).isoformat(),
    })
    assert result["qualification_decision"] == "failed"
    assert result["should_persist"] is False


# ---------------------------------------------------------------------------
# Node imports smoke test
# ---------------------------------------------------------------------------

def test_all_nodes_importable():
    """All 9 node functions must be importable."""
    assert callable(input_validation_node)
    assert callable(context_preparation_node)
    assert callable(applicant_profile_extraction_node)
    assert callable(intent_classification_node)
    assert callable(lead_scoring_node)
    assert callable(qualification_decision_node)
    assert callable(response_generation_node)
    assert callable(quality_validation_node)
    assert callable(persistence_node)
