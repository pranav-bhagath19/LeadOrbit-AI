"""Lead endpoints."""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, require_reviewer
from app.database.session import get_db
from app.models.applicant_profile import ApplicantProfile
from app.models.lead_assessment import LeadAssessment
from app.models.reddit_post import RedditPost
from app.models.response_draft import ResponseDraft
from app.models.user import User
from app.schemas.applicant_profile import ApplicantProfileOut
from app.schemas.common import PaginatedMeta, PaginationParams
from app.schemas.lead_assessment import LeadAssessmentOut
from app.schemas.response_draft import (
    ApproveRequest,
    ResponseDraftOut,
    ResponseDraftUpdate,
    SkipRequest,
)
from app.services.intelligence_service import generate_draft_for_post
from app.schemas.reddit_post import RedditPostOut

router = APIRouter()


def _lead_detail_query(db: Session, post_id: UUID):
    return (
        db.query(RedditPost)
        .options(
            joinedload(RedditPost.applicant_profile),
            joinedload(RedditPost.lead_assessment),
            joinedload(RedditPost.response_draft),
        )
        .filter(RedditPost.id == post_id)
    )


def _post_to_dict(post: RedditPost) -> dict:
    assessment = post.lead_assessment
    draft = post.response_draft
    return {
        "id": str(post.id),
        "reddit_post_id": post.reddit_post_id,
        "subreddit": post.subreddit,
        "title": post.title,
        "body": post.body,
        "permalink": post.permalink,
        "score": post.score,
        "num_comments": post.num_comments,
        "created_at_post": post.created_at_post.isoformat() if isinstance(post.created_at_post, datetime) else str(post.created_at_post),
        "collected_at": post.collected_at.isoformat() if isinstance(post.collected_at, datetime) else str(post.collected_at),
        "intent_category": assessment.intent_category if assessment else None,
        "intent_score": assessment.intent_score if assessment else None,
        "relevance_score": assessment.relevance_score if assessment else None,
        "urgency": assessment.urgency if assessment else None,
        "qualification_status": assessment.qualification_status if assessment else None,
        "draft_status": draft.status if draft else None,
    }


def _lead_detail(post: RedditPost) -> dict:
    base = _post_to_dict(post)
    return {
        **base,
        "body": post.body,
        "applicant_profile": (
            ApplicantProfileOut.model_validate(post.applicant_profile).model_dump(mode="json") if post.applicant_profile else None
        ),
        "lead_assessment": (
            LeadAssessmentOut.model_validate(post.lead_assessment).model_dump(mode="json") if post.lead_assessment else None
        ),
        "response_draft": (
            ResponseDraftOut.model_validate(post.response_draft).model_dump(mode="json") if post.response_draft else None
        ),
    }


@router.get("")
def list_leads(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    subreddit: Optional[str] = Query(None),
    intent_category: Optional[str] = Query(None),
    qualification_status: Optional[str] = Query(None),
    urgency: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort_by: str = Query("collected_at"),
    sort_order: str = Query("desc"),
):
    q = db.query(RedditPost).options(
        joinedload(RedditPost.lead_assessment),
        joinedload(RedditPost.response_draft),
    )
    if subreddit:
        q = q.filter(RedditPost.subreddit == subreddit)
    if intent_category:
        q = q.join(LeadAssessment).filter(LeadAssessment.intent_category == intent_category)
    if qualification_status:
        q = q.join(LeadAssessment).filter(LeadAssessment.qualification_status == qualification_status)
    if urgency:
        q = q.join(LeadAssessment).filter(LeadAssessment.urgency == urgency)
    if search:
        like = f"%{search}%"
        q = q.filter(or_(RedditPost.title.ilike(like), RedditPost.body.ilike(like)))

    total = q.count()

    sort_col = getattr(RedditPost, sort_by, RedditPost.collected_at)
    if sort_order == "asc":
        q = q.order_by(sort_col.asc())
    else:
        q = q.order_by(sort_col.desc())

    offset = (page - 1) * page_size
    items = q.offset(offset).limit(page_size).all()

    total_pages = (total + page_size - 1) // page_size
    return {
        "data": [_post_to_dict(item) for item in items],
        "meta": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        },
    }


@router.get("/{lead_id}")
def get_lead(lead_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    post = _lead_detail_query(db, lead_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Lead not found")
    return {"data": _lead_detail(post)}


@router.get("/{lead_id}/profile", response_model=ApplicantProfileOut)
def get_lead_profile(lead_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    profile = db.query(ApplicantProfile).filter(ApplicantProfile.post_id == lead_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.get("/{lead_id}/assessment", response_model=LeadAssessmentOut)
def get_lead_assessment(
    lead_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    assessment = db.query(LeadAssessment).filter(LeadAssessment.post_id == lead_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.get("/{lead_id}/draft", response_model=ResponseDraftOut)
def get_lead_draft(lead_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    draft = db.query(ResponseDraft).filter(ResponseDraft.post_id == lead_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    return draft


@router.post("/{lead_id}/generate-draft", response_model=ResponseDraftOut)
def generate_draft(
    lead_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(require_reviewer)
):
    post = db.query(RedditPost).filter(RedditPost.id == lead_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Lead not found")
    draft = generate_draft_for_post(post, db)
    return draft


@router.patch("/{lead_id}/draft", response_model=ResponseDraftOut)
def update_draft(
    lead_id: UUID,
    draft_in: ResponseDraftUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer),
):
    draft = db.query(ResponseDraft).filter(ResponseDraft.post_id == lead_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    if draft_in.draft_text is not None:
        draft.draft_text = draft_in.draft_text
    if draft_in.edited_text is not None:
        draft.edited_text = draft_in.edited_text
    if draft_in.status is not None:
        draft.status = draft_in.status
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft


@router.post("/{lead_id}/approve", response_model=ResponseDraftOut)
def approve_lead(
    lead_id: UUID,
    _: ApproveRequest = Depends(),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer),
):
    from datetime import datetime, timezone

    draft = db.query(ResponseDraft).filter(ResponseDraft.post_id == lead_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    draft.status = "approved"
    draft.reviewed_at = datetime.now(timezone.utc)
    draft.reviewed_by = current_user.id
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft


@router.post("/{lead_id}/skip", response_model=ResponseDraftOut)
def skip_lead(
    lead_id: UUID,
    skip_in: SkipRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_reviewer),
):
    from datetime import datetime, timezone

    draft = db.query(ResponseDraft).filter(ResponseDraft.post_id == lead_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    draft.status = "skipped"
    draft.reviewed_at = datetime.now(timezone.utc)
    draft.reviewed_by = current_user.id
    if skip_in.rejection_reason is not None:
        draft.edited_text = skip_in.rejection_reason
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft
