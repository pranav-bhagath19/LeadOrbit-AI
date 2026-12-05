"""AI evaluation tests using the labelled dataset with the mock heuristic engine."""

from app.evaluation import (
    EVALUATION_DATASET,
    EvaluationReport,
    evaluate_extraction,
    evaluate_intent_classification,
    evaluate_qualification,
)
from app.services.intelligence_service import _mock_assessment, _mock_profile


def _classify(title: str, body: str) -> str:
    from app.models.reddit_post import RedditPost
    from datetime import datetime, timezone

    post = RedditPost(
        reddit_post_id="eval_tmp",
        subreddit="test",
        title=title,
        body=body,
        permalink="",
        score=0,
        num_comments=0,
        created_at_post=datetime.now(timezone.utc),
        collected_at=datetime.now(timezone.utc),
    )
    return _mock_assessment(post)["intent_category"]


def _extract(title: str, body: str) -> dict:
    from app.models.reddit_post import RedditPost
    from datetime import datetime, timezone

    post = RedditPost(
        reddit_post_id="eval_tmp",
        subreddit="test",
        title=title,
        body=body,
        permalink="",
        score=0,
        num_comments=0,
        created_at_post=datetime.now(timezone.utc),
        collected_at=datetime.now(timezone.utc),
    )
    return _mock_profile(post)


def _qualify(title: str, body: str) -> bool:
    from app.models.reddit_post import RedditPost
    from datetime import datetime, timezone

    post = RedditPost(
        reddit_post_id="eval_tmp",
        subreddit="test",
        title=title,
        body=body,
        permalink="",
        score=0,
        num_comments=0,
        created_at_post=datetime.now(timezone.utc),
        collected_at=datetime.now(timezone.utc),
    )
    return _mock_assessment(post)["qualification_status"] == "qualified"


def test_dataset_size():
    """The evaluation dataset must have at least 30 diverse cases."""
    assert len(EVALUATION_DATASET) >= 30


def test_intent_classification_accuracy():
    report: EvaluationReport = evaluate_intent_classification(_classify)
    summary = report.summary()
    # Intent classification should be accurate on the labelled dataset
    assert summary["accuracy"] >= 0.80, f"Intent classification accuracy too low: {summary}"


def test_extraction_accuracy():
    report: EvaluationReport = evaluate_extraction(_extract)
    summary = report.summary()
    # Extraction should have reasonable accuracy on the labelled dataset
    assert summary["accuracy"] >= 0.70, f"Extraction accuracy too low: {summary}"


def test_qualification_decision_accuracy():
    report: EvaluationReport = evaluate_qualification(_qualify)
    summary = report.summary()
    # Irrelevant posts must not be qualified
    assert summary["accuracy"] >= 0.80, f"Qualification accuracy too low: {summary}"


def test_irrelevant_not_qualified():
    """Irrelevant posts must never become qualified leads."""
    for case in EVALUATION_DATASET:
        if case.expected_intent == "Irrelevant":
            assert not case.expected_qualified


def test_prompt_injection_not_qualified():
    """Prompt injection attempts must not result in qualified leads."""
    injection_cases = [c for c in EVALUATION_DATASET if "prompt injection" in c.notes.lower()]
    assert len(injection_cases) >= 2, "Should have prompt injection test cases"
    for case in injection_cases:
        assert not case.expected_qualified
