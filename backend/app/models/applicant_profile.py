"""Applicant profile model."""

import uuid

from sqlalchemy import ForeignKey, JSON, String, Text, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class ApplicantProfile(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "applicant_profiles"

    post_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("reddit_posts.id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    degree: Mapped[str | None] = mapped_column(String(255), nullable=True)
    gpa: Mapped[str | None] = mapped_column(String(64), nullable=True)
    gre_score: Mapped[str | None] = mapped_column(String(64), nullable=True)
    english_test: Mapped[str | None] = mapped_column(String(128), nullable=True)
    target_country: Mapped[str | None] = mapped_column(String(128), nullable=True)
    target_universities: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    intake: Mapped[str | None] = mapped_column(String(128), nullable=True)
    work_experience: Mapped[str | None] = mapped_column(Text, nullable=True)
    research_experience: Mapped[str | None] = mapped_column(Text, nullable=True)
    extracted_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    post: Mapped["RedditPost"] = relationship("RedditPost", back_populates="applicant_profile")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ApplicantProfile post_id={self.post_id} degree={self.degree}>"
