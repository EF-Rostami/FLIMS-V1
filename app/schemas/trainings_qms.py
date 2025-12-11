from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)

# Training Schemas
class TrainingRecordBase(BaseModel):
    training_title: str
    training_type: Optional[str] = None
    description: Optional[str] = None
    trainer: Optional[str] = None
    training_provider: Optional[str] = None
    planned_date: Optional[date] = None
    duration_hours: Optional[float] = None
    iso_clause: Optional[str] = None

class TrainingRecordCreate(TrainingRecordBase):
    user_id: int

class TrainingRecordUpdate(BaseModel):
    completion_date: Optional[date] = None
    expiry_date: Optional[date] = None
    status: Optional[TrainingStatus] = None
    certificate_number: Optional[str] = None
    assessment_score: Optional[float] = None
    assessment_passed: Optional[bool] = None
    notes: Optional[str] = None

class TrainingRecordResponse(TrainingRecordBase):
    id: int
    user_id: int
    completion_date: Optional[date] = None
    expiry_date: Optional[date] = None
    status: TrainingStatus
    certificate_number: Optional[str] = None
    assessment_score: Optional[float] = None
    assessment_passed: Optional[bool] = None
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Competency Schemas
class CompetencyRecordBase(BaseModel):
    competency_area: str
    description: Optional[str] = None
    required_level: Optional[str] = None
    current_level: Optional[str] = None
    assessment_date: Optional[date] = None
    assessor: Optional[str] = None
    evidence: Optional[str] = None
    valid_until: Optional[date] = None
    notes: Optional[str] = None

class CompetencyRecordCreate(CompetencyRecordBase):
    user_id: int

class CompetencyRecordResponse(CompetencyRecordBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True
