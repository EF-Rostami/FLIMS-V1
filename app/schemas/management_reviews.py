from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)



# Management Review Schemas
class ManagementReviewBase(BaseModel):
    review_number: str
    review_date: date
    attendees: Optional[List[str]] = None

class ManagementReviewCreate(ManagementReviewBase):
    policy_adequacy: Optional[str] = None
    changes_affecting_qms: Optional[str] = None
    previous_review_status: Optional[str] = None
    recent_audits_results: Optional[str] = None
    corrective_actions_status: Optional[str] = None
    customer_feedback: Optional[str] = None
    decisions_actions: Optional[str] = None
    improvements_needed: Optional[str] = None
    next_review_date: Optional[date] = None

class ManagementReviewUpdate(BaseModel):
    policy_adequacy: Optional[str] = None
    changes_affecting_qms: Optional[str] = None
    decisions_actions: Optional[str] = None
    improvements_needed: Optional[str] = None
    resource_requirements: Optional[str] = None
    action_items: Optional[List[dict]] = None
    minutes: Optional[str] = None

class ManagementReviewResponse(ManagementReviewBase):
    id: int
    policy_adequacy: Optional[str] = None
    changes_affecting_qms: Optional[str] = None
    decisions_actions: Optional[str] = None
    improvements_needed: Optional[str] = None
    action_items: Optional[Any] = None
    next_review_date: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True
