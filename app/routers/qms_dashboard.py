from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List
from datetime import date, timedelta
from app.database import get_db
from app.models import (User, Document, DocumentStatus, NonConformity,
                         NonConformityStatus, Audit, ChangeRequest, 
                         ChangeRequestStatus, CustomerFeedback)
from app.schemas import DashboardStats
from app.dependencies import get_current_active_user


router = APIRouter(prefix="/api/qms_dashboard", tags=["QMS_Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get dashboard statistics"""
    return DashboardStats(
        total_documents=db.query(func.count(Document.id)).scalar() or 0,
        documents_for_review=db.query(func.count(Document.id)).filter(
            Document.status == DocumentStatus.IN_REVIEW
        ).scalar() or 0,
        open_non_conformities=db.query(func.count(NonConformity.id)).filter(
            NonConformity.status != NonConformityStatus.CLOSED
        ).scalar() or 0,
        active_audits=db.query(func.count(Audit.id)).filter(
            Audit.status == "planned"
        ).scalar() or 0,
        pending_changes=db.query(func.count(ChangeRequest.id)).filter(
            ChangeRequest.status == ChangeRequestStatus.SUBMITTED
        ).scalar() or 0,
        open_customer_feedback=db.query(func.count(CustomerFeedback.id)).filter(
            CustomerFeedback.status == "open"
        ).scalar() or 0
    )

