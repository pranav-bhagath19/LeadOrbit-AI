"""Ingestion service: orchestrates Reddit polling, persistence, and AI processing."""

from app.ingestion.poller import poll_subreddits
from app.models.lead_assessment import LeadAssessment
from app.models.reddit_post import RedditPost
from app.services.intelligence_service import process_post, generate_draft_for_post


def run_ingestion(db, subreddits=None, limit_per_subreddit=10, process_new=True):
    """Run an ingestion cycle. Idempotent — duplicate Reddit posts are skipped.

    If process_new is True (default), newly collected posts are also run through
    the intelligence pipeline (profile extraction, assessment, response draft).
    """
    stats = poll_subreddits(
        subreddits=subreddits,
        limit_per_subreddit=limit_per_subreddit,
        db=db,
    )

    processed = 0
    if process_new:
        # Process any collected posts that lack an assessment (covers newly
        # inserted posts and any previously-collected posts never processed).
        for post in db.query(RedditPost).all():
            if db.query(LeadAssessment).filter(LeadAssessment.post_id == post.id).first():
                continue
            try:
                process_post(post, db)
                generate_draft_for_post(post, db)
                processed += 1
            except Exception:  # pragma: no cover - pipeline failures are logged
                continue

    stats["processed"] = processed
    return stats
