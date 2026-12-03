"""Reddit post model."""

from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class RedditPost(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "reddit_posts"

    reddit_post_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    subreddit: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    body: Mapped[str] = mapped_column(Text, default="", nullable=False)
    permalink: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    num_comments: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at_post: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    collected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    applicant_profile: Mapped["ApplicantProfile | None"] = relationship(
        "ApplicantProfile", back_populates="post", uselist=False, cascade="all, delete-orphan"
    )
    lead_assessment: Mapped["LeadAssessment | None"] = relationship(
        "LeadAssessment", back_populates="post", uselist=False, cascade="all, delete-orphan"
    )
    response_draft: Mapped["ResponseDraft | None"] = relationship(
        "ResponseDraft", back_populates="post", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<RedditPost id={self.reddit_post_id} subreddit={self.subreddit}>"
