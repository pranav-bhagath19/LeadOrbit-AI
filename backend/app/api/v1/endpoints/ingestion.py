"""Ingestion endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.database.session import get_db
from app.models.user import User
from app.services.ingestion_service import run_ingestion

router = APIRouter()


@router.post("/run")
def run_ingestion_endpoint(db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    stats = run_ingestion(db)
    return {"data": stats}
