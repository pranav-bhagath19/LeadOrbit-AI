"""User model."""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class User(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="reviewer", nullable=False)  # admin | reviewer

    response_drafts: Mapped[list["ResponseDraft"]] = relationship(
        "ResponseDraft", back_populates="reviewed_by_user", foreign_keys="[ResponseDraft.reviewed_by]"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User email={self.email} role={self.role}>"
