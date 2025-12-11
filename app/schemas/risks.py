from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)


# Risk/Opportunity Schemas
class RiskOpportunityBase(BaseModel):
    reference_number: str
    type: str
    category: Optional[str] = None
    description: str
    context: Optional[str] = None
    likelihood: Optional[int] = Field(None, ge=1, le=5)
    impact: Optional[int] = Field(None, ge=1, le=5)
    iso_clause: Optional[str] = None

class RiskOpportunityCreate(RiskOpportunityBase):
    responsible_person_id: Optional[int] = None

class RiskOpportunityUpdate(BaseModel):
    mitigation_strategy: Optional[str] = None
    action_plan: Optional[str] = None
    target_date: Optional[date] = None
    status: Optional[str] = None
    residual_likelihood: Optional[int] = Field(None, ge=1, le=5)
    residual_impact: Optional[int] = Field(None, ge=1, le=5)

class RiskOpportunityResponse(RiskOpportunityBase):
    id: int
    risk_level: Optional[int] = None
    mitigation_strategy: Optional[str] = None
    action_plan: Optional[str] = None
    responsible_person_id: Optional[int] = None
    target_date: Optional[date] = None
    status: Optional[str] = None
    residual_likelihood: Optional[int] = None
    residual_impact: Optional[int] = None
    residual_risk_level: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
