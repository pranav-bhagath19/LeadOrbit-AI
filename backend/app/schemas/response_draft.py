"""Response draft schemas."""

from datetime import datetime
import uuid
from typing import Optional

from pydantic import BaseModel, Field


class ResponseDraftBase(BaseModel):
    draft_text: str
    quality_score: Optional[float] = Field(default=None, ge=0, le=1)
    status: str = "draft"  # draft | edited | approved | skipped | rejected
    edited_text: Optional[str] = None


class ResponseDraftCreate(ResponseDraftBase):
    pass


class ResponseDraftUpdate(BaseModel):
    draft_text: Optional[str] = None
    edited_text: Optional[str] = None
    status: Optional[str] = None


class ResponseDraftOut(ResponseDraftBase):
    id: uuid.UUID
    post_id: uuid.UUID
    created_at: datetime
    reviewed_at: Optional[datetime] = None
    reviewed_by: Optional[uuid.UUID] = None

    model_config = {"from_attributes": True}


class ApproveRequest(BaseModel):
    pass


class SkipRequest(BaseModel):
    rejection_reason: Optional[str] = None
