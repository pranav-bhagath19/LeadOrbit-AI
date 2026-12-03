"""Response draft model."""

from datetime import datetime
import uuid

from sqlalchemy import DateTime, ForeignKey, Float, String, Text, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class ResponseDraft(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "response_drafts"

    post_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("reddit_posts.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    draft_text: Mapped[str] = mapped_column(Text, nullable=False)
    quality_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="draft", index=True, nullable=False)
    # draft | edited | approved | skipped | rejected
    edited_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    post: Mapped["RedditPost"] = relationship("RedditPost", back_populates="response_draft")
    reviewed_by_user: Mapped["User | None"] = relationship(
        "User", back_populates="response_drafts", foreign_keys=[reviewed_by]
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ResponseDraft post_id={self.post_id} status={self.status}>"
