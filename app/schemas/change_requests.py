from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)




# Change Request Schemas
class ChangeRequestBase(BaseModel):
    request_number: str
    title: str
    description: str
    justification: str
    change_type: Optional[str] = None
    affected_areas: Optional[List[str]] = None
    affected_documents: Optional[List[str]] = None

class ChangeRequestCreate(ChangeRequestBase):
    pass

class ChangeRequestUpdate(BaseModel):
    status: Optional[ChangeRequestStatus] = None
    impact_assessment: Optional[str] = None
    risk_assessment: Optional[str] = None
    implementation_plan: Optional[str] = None
    implementation_date: Optional[date] = None
    reviewed_by_id: Optional[int] = None
    approved_by_id: Optional[int] = None
    review_notes: Optional[str] = None
    approval_notes: Optional[str] = None

class ChangeRequestResponse(ChangeRequestBase):
    id: int
    requested_by_id: int
    status: ChangeRequestStatus
    impact_assessment: Optional[str] = None
    risk_assessment: Optional[str] = None
    implementation_plan: Optional[str] = None
    implementation_date: Optional[date] = None
    reviewed_by_id: Optional[int] = None
    approved_by_id: Optional[int] = None
    review_notes: Optional[str] = None
    approval_notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
