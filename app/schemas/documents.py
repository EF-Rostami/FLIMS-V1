from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime, date
from app.models import (
    DocumentStatus, DocumentType, AuditType,
    NonConformityStatus, NonConformitySeverity, ChangeRequestStatus, TrainingStatus
)

# Document Schemas
class DocumentBase(BaseModel):
    document_number: str
    title: str
    document_type: DocumentType
    description: Optional[str] = None
    content: Optional[str] = None
    iso_clause: Optional[str] = None
    keywords: Optional[str] = None

class DocumentCreate(DocumentBase):
    pass

class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    status: Optional[DocumentStatus] = None
    version: Optional[str] = None
    review_date: Optional[date] = None
    keywords: Optional[str] = None

class DocumentResponse(DocumentBase):
    id: int
    version: str
    status: DocumentStatus
    created_by_id: int
    approved_by_id: Optional[int] = None
    effective_date: Optional[date] = None
    review_date: Optional[date] = None
    approval_date: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True

class DocumentRevisionCreate(BaseModel):
    version: str
    changes_summary: str

class DocumentRevisionResponse(BaseModel):
    id: int
    document_id: int
    version: str
    changes_summary: Optional[str] = None
    revision_date: datetime
    revised_by_id: int

    class Config:
        from_attributes = True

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

class AuditResponse(AuditBase):
    id: int
    lead_auditor_id: int
    audit_team: Optional[Any] = None
    actual_date: Optional[date] = None
    findings_summary: Optional[str] = None
    recommendations: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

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

    class Config:
        from_attributes = True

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
