from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)



# Customer Feedback Schemas
class CustomerFeedbackBase(BaseModel):
    feedback_number: str
    customer_name: str
    contact_person: Optional[str] = None
    contact_email: Optional[str] = None
    feedback_type: str
    feedback_date: date
    service_test: Optional[str] = None
    description: str
    severity: Optional[str] = None

class CustomerFeedbackCreate(CustomerFeedbackBase):
    responsible_person_id: Optional[int] = None

class CustomerFeedbackUpdate(BaseModel):
    investigation: Optional[str] = None
    root_cause: Optional[str] = None
    corrective_action: Optional[str] = None
    response_date: Optional[date] = None
    response_text: Optional[str] = None
    status: Optional[str] = None
    closure_date: Optional[date] = None
    customer_satisfaction: Optional[str] = None

class CustomerFeedbackResponse(CustomerFeedbackBase):
    id: int
    investigation: Optional[str] = None
    root_cause: Optional[str] = None
    corrective_action: Optional[str] = None
    responsible_person_id: Optional[int] = None
    response_date: Optional[date] = None
    response_text: Optional[str] = None
    status: Optional[str] = None
    closure_date: Optional[date] = None
    customer_satisfaction: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
