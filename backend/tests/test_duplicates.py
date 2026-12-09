"""Duplicate detection tests."""

from sqlalchemy.exc import IntegrityError

from app.models.reddit_post import RedditPost


def test_duplicate_reddit_post_id_rejected(db):
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    db.add(RedditPost(
        reddit_post_id="dup_001", subreddit="gradadmissions", title="T", body="B",
        permalink="https://reddit.com/x", score=1, num_comments=0,
        created_at_post=now, collected_at=now,
    ))
    db.commit()
    db.add(RedditPost(
        reddit_post_id="dup_001", subreddit="gradadmissions", title="T2", body="B2",
        permalink="https://reddit.com/y", score=2, num_comments=1,
        created_at_post=now, collected_at=now,
    ))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return
    raise AssertionError("Expected IntegrityError for duplicate reddit_post_id")
