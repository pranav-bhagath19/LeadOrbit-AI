"""Lead assessment schemas."""

import uuid

from pydantic import BaseModel, Field


class LeadAssessmentBase(BaseModel):
    intent_category: str
    intent_score: int = Field(ge=1, le=10)
    relevance_score: float = Field(ge=0, le=1)
    confidence_score: float = Field(ge=0, le=1)
    urgency: str  # low | medium | high
    qualification_status: str = "pending"  # pending | qualified | skipped | rejected
    explanation: str = ""


class LeadAssessmentCreate(LeadAssessmentBase):
    pass


class LeadAssessmentOut(LeadAssessmentBase):
    id: uuid.UUID
    post_id: uuid.UUID

    model_config = {"from_attributes": True}
