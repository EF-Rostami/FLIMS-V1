from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)


# Calibration Schedule Schema
class CalibrationScheduleBase(BaseModel):
    equipment_id: str
    equipment_name: str
    location: Optional[str] = None
    calibration_frequency_months: int
    next_calibration_date: date
    calibration_provider: Optional[str] = None

class CalibrationScheduleCreate(CalibrationScheduleBase):
    last_calibration_date: Optional[date] = None

class CalibrationScheduleUpdate(BaseModel):
    last_calibration_date: Optional[date] = None
    next_calibration_date: Optional[date] = None
    status: Optional[str] = None
    reminder_sent: Optional[bool] = None
    notes: Optional[str] = None

class CalibrationScheduleResponse(CalibrationScheduleBase):
    id: int
    last_calibration_date: Optional[date] = None
    status: Optional[str] = None
    reminder_sent: bool
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Dashboard Statistics
class DashboardStats(BaseModel):
    total_documents: int
    documents_for_review: int
    open_non_conformities: int
    overdue_calibrations: int
    pending_trainings: int
    active_audits: int
    pending_changes: int
    open_customer_feedback: int
