"""Automation log model."""

import uuid

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDMixin


class AutomationLog(Base, TimestampMixin, UUIDMixin):
    __tablename__ = "automation_logs"

    workflow_name: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)  # success | failure | partial
    message: Mapped[str] = mapped_column(Text, default="", nullable=False)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<AutomationLog workflow={self.workflow_name} status={self.status}>"
