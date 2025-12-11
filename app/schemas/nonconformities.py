from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)



# Non-Conformity Schemas
class NonConformityBase(BaseModel):
    nc_number: str
    title: str
    description: str
    severity: NonConformitySeverity
    source: Optional[str] = None
    department: Optional[str] = None
    process: Optional[str] = None
    detected_date: date
    iso_clause: Optional[str] = None

class NonConformityCreate(NonConformityBase):
    detected_by_id: Optional[int] = None
    responsible_person_id: Optional[int] = None

class NonConformityUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[NonConformityStatus] = None
    responsible_person_id: Optional[int] = None
    root_cause_analysis: Optional[str] = None
    corrective_action: Optional[str] = None
    preventive_action: Optional[str] = None
    target_closure_date: Optional[date] = None
    actual_closure_date: Optional[date] = None
    verification_notes: Optional[str] = None
    effectiveness_review: Optional[str] = None
    effectiveness_review_date: Optional[date] = None

class NonConformityResponse(NonConformityBase):
    id: int
    status: NonConformityStatus
    detected_by_id: Optional[int] = None
    responsible_person_id: Optional[int] = None
    root_cause_analysis: Optional[str] = None
    corrective_action: Optional[str] = None
    preventive_action: Optional[str] = None
    target_closure_date: Optional[date] = None
    actual_closure_date: Optional[date] = None
    verification_notes: Optional[str] = None
    effectiveness_review: Optional[str] = None
    effectiveness_review_date: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True
