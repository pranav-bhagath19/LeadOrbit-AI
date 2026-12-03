"""Dashboard endpoints."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.automation_log import AutomationLog
from app.models.lead_assessment import LeadAssessment
from app.models.reddit_post import RedditPost
from app.models.response_draft import ResponseDraft
from app.models.user import User

router = APIRouter()


def _lead_summary(post: RedditPost) -> dict:
    assessment = post.lead_assessment
    draft = post.response_draft
    return {
        "id": str(post.id),
        "reddit_post_id": post.reddit_post_id,
        "subreddit": post.subreddit,
        "title": post.title,
        "score": post.score,
        "num_comments": post.num_comments,
        "collected_at": post.collected_at.isoformat() if hasattr(post.collected_at, "isoformat") else str(post.collected_at),
        "intent_category": assessment.intent_category if assessment else None,
        "qualification_status": assessment.qualification_status if assessment else None,
        "urgency": assessment.urgency if assessment else None,
        "draft_status": draft.status if draft else None,
    }


def _log_summary(log: AutomationLog) -> dict:
    return {
        "id": str(log.id),
        "workflow_name": log.workflow_name,
        "status": log.status,
        "message": log.message,
        "created_at": log.created_at.isoformat() if hasattr(log.created_at, "isoformat") else str(log.created_at),
    }


@router.get("/overview")
def dashboard_overview(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    total_posts = db.query(RedditPost).count()
    relevant_posts = (
        db.query(LeadAssessment).filter(LeadAssessment.relevance_score >= 0.5).count()
    )
    qualified_leads = (
        db.query(LeadAssessment).filter(LeadAssessment.qualification_status == "qualified").count()
    )
    high_priority = (
        db.query(LeadAssessment).filter(LeadAssessment.urgency == "high").count()
    )
    pending_approvals = (
        db.query(ResponseDraft).filter(ResponseDraft.status == "draft").count()
    )
    approved_responses = (
        db.query(ResponseDraft).filter(ResponseDraft.status == "approved").count()
    )

    recent_leads = [
        _lead_summary(p)
        for p in db.query(RedditPost)
        .order_by(RedditPost.collected_at.desc())
        .limit(5)
        .all()
    ]
    latest_activity = [
        _log_summary(l)
        for l in db.query(AutomationLog)
        .order_by(AutomationLog.created_at.desc())
        .limit(5)
        .all()
    ]

    return {
        "data": {
            "total_posts_discovered": total_posts,
            "relevant_posts": relevant_posts,
            "qualified_leads": qualified_leads,
            "high_priority_leads": high_priority,
            "pending_approvals": pending_approvals,
            "approved_responses": approved_responses,
            "recent_leads": recent_leads,
            "latest_automation_activity": latest_activity,
        }
    }
