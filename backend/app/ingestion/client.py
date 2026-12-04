"""Reddit ingestion client (PRAW wrapper) with demo/mock mode."""

from datetime import datetime, timezone
from typing import Optional

from app.core.config import settings


class RedditClient:
    """Thin wrapper around PRAW. Falls back to demo mode when credentials are absent."""

    def __init__(self):
        self.demo_mode = settings.demo_mode or not (
            settings.reddit_client_id and settings.reddit_client_secret
        )
        self._reddit = None
        if not self.demo_mode:
            import praw  # type: ignore

            self._reddit = praw.Reddit(
                client_id=settings.reddit_client_id,
                client_secret=settings.reddit_client_secret,
                user_agent=settings.reddit_user_agent,
                read_only=True,
            )

    def is_demo(self) -> bool:
        return self.demo_mode

    def fetch_new_posts(self, subreddit: str, limit: int = 10):
        """Yield post dicts with the fields we persist. Demo mode returns []."""
        if self.demo_mode:
            return []
        subreddit = self._reddit.subreddit(subreddit)
        for post in subreddit.new(limit=limit):
            yield {
                "reddit_post_id": post.id,
                "subreddit": str(post.subreddit),
                "title": post.title or "",
                "body": post.selftext or "",
                "permalink": f"https://reddit.com{post.permalink}",
                "score": post.score or 0,
                "num_comments": post.num_comments or 0,
                "created_at": post.created_utc,
                "collected_at": datetime.now(timezone.utc),
            }
