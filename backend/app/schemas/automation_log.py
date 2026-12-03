"""Automation log schemas."""

from datetime import datetime
import uuid
from typing import Optional

from pydantic import BaseModel


class AutomationLogBase(BaseModel):
    workflow_name: str
    status: str  # success | failure | partial
    message: str = ""


class AutomationLogCreate(AutomationLogBase):
    pass


class AutomationLogOut(AutomationLogBase):
    id: uuid.UUID
    created_at: datetime

    model_config = {"from_attributes": True}
