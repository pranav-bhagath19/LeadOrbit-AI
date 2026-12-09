"""Lead assessment model."""

import uuid

from sqlalchemy import ForeignKey, Float, Integer, String, Text, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class LeadAssessment(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "lead_assessments"

    post_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("reddit_posts.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    intent_category: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    intent_score: Mapped[int] = mapped_column(Integer, nullable=False)
    relevance_score: Mapped[float] = mapped_column(Float, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    urgency: Mapped[str] = mapped_column(String(32), nullable=False)  # low | medium | high
    qualification_status: Mapped[str] = mapped_column(
        String(32), default="pending", index=True, nullable=False
    )  # pending | qualified | skipped | rejected
    explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)

    post: Mapped["RedditPost"] = relationship("RedditPost", back_populates="lead_assessment")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<LeadAssessment post_id={self.post_id} intent={self.intent_category}>"
