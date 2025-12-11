from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)



# Quality Objective Schemas
class QualityObjectiveBase(BaseModel):
    objective_number: str
    title: str
    description: str
    iso_clause: Optional[str] = None
    strategic_goal: Optional[str] = None
    measurable_target: str
    measurement_method: Optional[str] = None
    target_date: Optional[date] = None

class QualityObjectiveCreate(QualityObjectiveBase):
    responsible_person_id: Optional[int] = None

class QualityObjectiveUpdate(BaseModel):
    status: Optional[str] = None
    progress_notes: Optional[str] = None
    current_value: Optional[str] = None
    last_review_date: Optional[date] = None

class QualityObjectiveResponse(QualityObjectiveBase):
    id: int
    responsible_person_id: Optional[int] = None
    start_date: Optional[date] = None
    status: Optional[str] = None
    progress_notes: Optional[str] = None
    current_value: Optional[str] = None
    review_frequency: Optional[str] = None
    last_review_date: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True
