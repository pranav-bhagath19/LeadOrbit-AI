"""Applicant profile schemas."""

import uuid

from pydantic import BaseModel


class ApplicantProfileBase(BaseModel):
    degree: str | None = None
    gpa: str | None = None
    gre_score: str | None = None
    english_test: str | None = None
    target_country: str | None = None
    target_universities: list[str] | None = None
    intake: str | None = None
    work_experience: str | None = None
    research_experience: str | None = None
    extracted_data: dict | None = None


class ApplicantProfileCreate(ApplicantProfileBase):
    pass


class ApplicantProfileOut(ApplicantProfileBase):
    id: uuid.UUID
    post_id: uuid.UUID

    model_config = {"from_attributes": True}
