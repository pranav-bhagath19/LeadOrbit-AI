"""n8n webhook endpoints."""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.models.automation_log import AutomationLog
from app.models.response_draft import ResponseDraft

router = APIRouter()


class LeadEvent(BaseModel):
    lead_id: str
    action: str  # approve | skip | notify
    rejection_reason: Optional[str] = None
    source: Optional[str] = "n8n"


def _log(db: Session, workflow_name: str, status: str, message: str):
    db.add(AutomationLog(workflow_name=workflow_name, status=status, message=message))
    db.commit()


@router.post("/n8n/lead-event")
def n8n_lead_event(
    event: LeadEvent,
    x_webhook_secret: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    if x_webhook_secret != settings.n8n_webhook_secret:
        _log(db, "n8n-lead-event", "failure", "Invalid webhook secret")
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    draft = db.query(ResponseDraft).filter(ResponseDraft.id == event.lead_id).first()
    if not draft:
        _log(db, "n8n-lead-event", "failure", f"Draft not found: {event.lead_id}")
        raise HTTPException(status_code=404, detail="Draft not found")

    if event.action == "approve":
        draft.status = "approved"
        draft.reviewed_at = datetime.now(timezone.utc)
        message = f"Lead {event.lead_id} approved via n8n"
    elif event.action == "skip":
        draft.status = "skipped"
        draft.reviewed_at = datetime.now(timezone.utc)
        if event.rejection_reason:
            draft.edited_text = event.rejection_reason
        message = f"Lead {event.lead_id} skipped via n8n"
    else:
        _log(db, "n8n-lead-event", "failure", f"Unknown action: {event.action}")
        raise HTTPException(status_code=400, detail="Unknown action")

    db.add(draft)
    db.commit()
    db.refresh(draft)
    _log(db, "n8n-lead-event", "success", message)
    return {"data": {"status": draft.status, "message": message}}
