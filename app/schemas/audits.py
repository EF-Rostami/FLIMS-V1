from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)


# Audit Schemas
class AuditBase(BaseModel):
    audit_number: str
    audit_type: AuditType
    title: str
    scope: Optional[str] = None
    planned_date: Optional[date] = None
    areas_audited: Optional[List[str]] = None
    iso_clauses: Optional[List[str]] = None

class AuditCreate(AuditBase):
    audit_team: Optional[List[int]] = None

class AuditUpdate(BaseModel):
    title: Optional[str] = None
    scope: Optional[str] = None
    actual_date: Optional[date] = None
    findings_summary: Optional[str] = None
    recommendations: Optional[str] = None
    status: Optional[str] = None

class MinimalUserResponse(BaseModel):
    id: int
    first_name: str = Field(..., validation_alias='firstName') 
    last_name: str = Field(..., validation_alias='lastName')
    email: str
    model_config = ConfigDict(
        from_attributes=True, 
        # Optional: Allow population by field name or alias (snake_case or camelCase)
        populate_by_name=True 
    )

class AuditResponse(AuditBase):
    id: int
    lead_auditor_id: int
    audit_team: Optional[Any] = None
    actual_date: Optional[date] = None
    findings_summary: Optional[str] = None
    recommendations: Optional[str] = None
    status: str
    created_at: datetime
    lead_auditor: MinimalUserResponse
    model_config = ConfigDict(from_attributes=True)

    

class AuditFindingCreate(BaseModel):
    finding_number: str
    iso_clause: Optional[str] = None
    finding_type: str
    severity: Optional[NonConformitySeverity] = None
    description: str
    evidence: Optional[str] = None
    requirement: Optional[str] = None
    area: Optional[str] = None
    responsible_person: Optional[str] = None
    

class AuditFindingResponse(AuditFindingCreate):
    id: int
    audit_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

    
