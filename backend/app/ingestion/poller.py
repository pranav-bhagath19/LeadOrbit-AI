"""Incremental Reddit polling with duplicate detection."""

from datetime import datetime, timezone

from app.core.config import settings
from app.core.logging import logger
from app.database.session import SessionLocal
from app.ingestion.client import RedditClient
from app.ingestion.mock import MOCK_POSTS
from app.models.reddit_post import RedditPost


def _to_datetime(value) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    return datetime.fromtimestamp(float(value), tz=timezone.utc)


def poll_subreddits(subreddits=None, limit_per_subreddit=10, db=None):
    """Poll configured subreddits for new posts. Idempotent: skips existing reddit_post_id."""
    close_db = False
    if db is None:
        db = SessionLocal()
        close_db = True
    subreddits = subreddits or settings.reddit_subreddits
    client = RedditClient()

    inserted = 0
    skipped = 0
    seen_ids = set()

    try:
        source_posts = []
        if client.is_demo():
            source_posts = MOCK_POSTS
        else:
            for subreddit in subreddits:
                try:
                    for post in client.fetch_new_posts(subreddit, limit=limit_per_subreddit):
                        source_posts.append(post)
                except Exception as exc:
                    logger.error("error polling r/%s: %s", subreddit, exc)

        existing_ids = {
            row[0]
            for row in db.query(RedditPost.reddit_post_id).filter(
                RedditPost.reddit_post_id.in_([p["reddit_post_id"] for p in source_posts])
            ).all()
        }

        for post in source_posts:
            pid = post["reddit_post_id"]
            if pid in seen_ids or pid in existing_ids:
                skipped += 1
                continue
            seen_ids.add(pid)
            db.add(
                RedditPost(
                    reddit_post_id=pid,
                    subreddit=post["subreddit"],
                    title=post["title"],
                    body=post["body"],
                    permalink=post.get("permalink", ""),
                    score=post.get("score", 0),
                    num_comments=post.get("num_comments", 0),
                    created_at_post=_to_datetime(post.get("created_at", datetime.now(timezone.utc))),
                    collected_at=datetime.now(timezone.utc),
                )
            )
            inserted += 1

        db.commit()
        logger.info("ingestion complete: inserted=%d skipped=%d total=%d demo=%s", inserted, skipped, len(source_posts), client.is_demo())
        return {"inserted": inserted, "skipped": skipped, "total": len(source_posts), "demo_mode": client.is_demo()}
    finally:
        if close_db:
            db.close()
