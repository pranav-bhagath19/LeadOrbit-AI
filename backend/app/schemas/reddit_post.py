"""Reddit post schemas."""

from datetime import datetime
import uuid

from pydantic import BaseModel, Field


class RedditPostBase(BaseModel):
    reddit_post_id: str
    subreddit: str
    title: str
    body: str = ""
    permalink: str = ""
    score: int = 0
    num_comments: int = 0
    created_at_post: datetime
    collected_at: datetime


class RedditPostCreate(RedditPostBase):
    pass


class RedditPostOut(RedditPostBase):
    id: uuid.UUID

    model_config = {"from_attributes": True}
