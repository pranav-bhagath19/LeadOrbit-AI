"""Pydantic structured output schemas for the LangGraph intelligence pipeline.

All schemas are designed for Gemini structured output generation. Missing
values are null. No hallucination of student information.
"""

from typing import List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 1. Applicant Profile Extraction
# ---------------------------------------------------------------------------

class ApplicantProfileOutput(BaseModel):
    """Structured applicant profile extracted from a Reddit post.

    All fields are Optional — missing values are null. Never hallucinate.
    """

    degree: Optional[str] = Field(
        default=None,
        description="Target degree (e.g., 'MS Computer Science', 'PhD CS').",
    )
    gpa: Optional[str] = Field(
        default=None,
        description="Undergraduate GPA/CGPA as stated (e.g., '8.7', '3.4').",
    )
    gre_score: Optional[str] = Field(
        default=None, description="GRE score as stated (e.g., '320')."
    )
    english_test: Optional[str] = Field(
        default=None,
        description="English test score (IELTS/TOEFL) as stated.",
    )
    target_country: Optional[str] = Field(
        default=None, description="Target country for admission (e.g., 'USA')."
    )
    target_universities: List[str] = Field(
        default_factory=list,
        description="Target universities explicitly named by the student.",
    )
    intake: Optional[str] = Field(
        default=None, description="Admission intake (e.g., 'Fall 2027')."
    )
    work_experience: Optional[str] = Field(
        default=None, description="Work experience mentioned by the student."
    )
    research_experience: Optional[str] = Field(
        default=None, description="Research experience mentioned by the student."
    )
    primary_query: Optional[str] = Field(
        default=None,
        description="The student's primary question or concern in one sentence.",
    )


# ---------------------------------------------------------------------------
# 2. Intent Classification
# ---------------------------------------------------------------------------

class IntentClassificationOutput(BaseModel):
    """Intent classification result for a Reddit post."""

    intent_category: str = Field(
        description=(
            "One of: Profile evaluation, University shortlisting, SOP assistance, "
            "Scholarship inquiry, Application guidance, Visa-related inquiry, "
            "General admissions question, Irrelevant."
        )
    )
    confidence: float = Field(
        default=0.0, ge=0.0, le=1.0,
        description="Model confidence in the classification (0.0 to 1.0).",
    )
    reasoning: str = Field(
        default="",
        description="Brief evidence-based explanation for the classification.",
    )


# ---------------------------------------------------------------------------
# 3. Lead Scoring
# ---------------------------------------------------------------------------

class LeadScoringOutput(BaseModel):
    """Lead scoring result."""

    intent_score: int = Field(
        default=1, ge=1, le=10,
        description="Intent score from 1 (low) to 10 (high).",
    )
    relevance_score: float = Field(
        default=0.0, ge=0.0, le=1.0,
        description="Relevance to admissions consulting (0.0 to 1.0).",
    )
    confidence_score: float = Field(
        default=0.0, ge=0.0, le=1.0,
        description="Model confidence in the scores (0.0 to 1.0).",
    )
    urgency: str = Field(
        default="low",
        description="Urgency level: low, medium, or high.",
    )
    qualification_status: str = Field(
        default="pending",
        description="pending, qualified, skipped, or rejected.",
    )
    explanation: str = Field(
        default="",
        description="Evidence-based scoring explanation.",
    )


# ---------------------------------------------------------------------------
# 4. Response Draft Generation
# ---------------------------------------------------------------------------

class ResponseDraftOutput(BaseModel):
    """AI-generated response draft for a Reddit post."""

    draft_text: str = Field(
        default="",
        description="Helpful, non-spammy response text. Empty for irrelevant posts.",
    )
    quality_score: Optional[float] = Field(
        default=None, ge=0.0, le=1.0,
        description="Self-assessed quality of the draft (0.0 to 1.0).",
    )
    contains_unsupported_claims: bool = Field(
        default=False,
        description="True if the draft contains fabricated statistics or guarantees.",
    )
    contains_spam: bool = Field(
        default=False,
        description="True if the draft reads like spam or aggressive sales pitch.",
    )
    contains_pii: bool = Field(
        default=False,
        description="True if the draft repeats personal information unnecessarily.",
    )


# ---------------------------------------------------------------------------
# 5. Quality Validation
# ---------------------------------------------------------------------------

class QualityValidationOutput(BaseModel):
    """Quality validation result for a generated response draft."""

    passed: bool = Field(
        default=False,
        description="True if the draft passes all quality checks.",
    )
    issues: List[str] = Field(
        default_factory=list,
        description="List of quality issues found (empty if passed).",
    )
    recommended_action: str = Field(
        default="approve",
        description="approve, regenerate, or flag_for_manual_review.",
    )
    revised_text: Optional[str] = Field(
        default=None,
        description="Revised draft text if regeneration is recommended.",
    )


__all__ = [
    "ApplicantProfileOutput",
    "IntentClassificationOutput",
    "LeadScoringOutput",
    "ResponseDraftOutput",
    "QualityValidationOutput",
]
