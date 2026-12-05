"""Intelligence pipeline tests (demo mode)."""

from datetime import datetime, timezone

import uuid

from app.models.reddit_post import RedditPost
from app.services.intelligence_service import generate_draft_for_post, process_post


def _make_post(db, reddit_post_id="intel_test_001"):
    post = RedditPost(
        reddit_post_id=reddit_post_id,
        subreddit="gradadmissions",
        title="Profile evaluation for MS Computer Science Fall 2027",
        body="I have 8.7 CGPA, GRE 320, IELTS 7.5. Looking for MS CS in USA.",
        permalink="https://reddit.com/r/gradadmissions/comments/intel_test_001/",
        score=20,
        num_comments=5,
        created_at_post=datetime.now(timezone.utc),
        collected_at=datetime.now(timezone.utc),
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def test_process_post_creates_assessment_and_profile(db):
    post = _make_post(db)
    result = process_post(post, db)
    assert result["demo_mode"] is True
    assessment = result["assessment"]
    profile = result["profile"]

    assert 1 <= assessment.intent_score <= 10
    assert 0 <= assessment.relevance_score <= 1
    assert 0 <= assessment.confidence_score <= 1
    assert assessment.urgency in ("low", "medium", "high")
    assert assessment.qualification_status in ("pending", "qualified", "skipped", "rejected")
    assert assessment.explanation
    assert profile.post_id == post.id


def test_generate_draft_for_post(db):
    post = _make_post(db)
    draft = generate_draft_for_post(post, db)
    assert draft.post_id == post.id
    assert draft.draft_text
    assert draft.status == "draft"

    draft2 = generate_draft_for_post(post, db)
    assert draft2.id == draft.id
    assert draft2.status == "draft"
