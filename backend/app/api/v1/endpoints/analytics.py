"""Analytics endpoints."""

from sqlalchemy import func
from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.lead_assessment import LeadAssessment
from app.models.reddit_post import RedditPost
from app.models.user import User

router = APIRouter()


@router.get("/overview")
def analytics_overview(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    intent_distribution = (
        db.query(LeadAssessment.intent_category, func.count(LeadAssessment.id))
        .group_by(LeadAssessment.intent_category)
        .all()
    )
    qualification_distribution = (
        db.query(LeadAssessment.qualification_status, func.count(LeadAssessment.id))
        .group_by(LeadAssessment.qualification_status)
        .all()
    )
    urgency_distribution = (
        db.query(LeadAssessment.urgency, func.count(LeadAssessment.id))
        .group_by(LeadAssessment.urgency)
        .all()
    )
    total = db.query(RedditPost).count()
    return {
        "data": {
            "total_leads": total,
            "intent_distribution": [{"category": c, "count": n} for c, n in intent_distribution],
            "qualification_distribution": [{"status": s, "count": n} for s, n in qualification_distribution],
            "urgency_distribution": [{"urgency": u, "count": n} for u, n in urgency_distribution],
        }
    }


@router.get("/leads")
def analytics_leads(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Leads collected over time (by day)
    rows = (
        db.query(
            func.date(RedditPost.collected_at).label("day"),
            func.count(RedditPost.id).label("count"),
        )
        .group_by(func.date(RedditPost.collected_at))
        .order_by(func.date(RedditPost.collected_at))
        .all()
    )
    return {"data": [{"day": str(r.day), "count": r.count} for r in rows]}
