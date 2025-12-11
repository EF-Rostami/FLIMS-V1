from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean, Enum as SQLEnum, Date, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum


class DocumentStatus(str, enum.Enum):
    DRAFT = "draft"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    OBSOLETE = "obsolete"

class DocumentType(str, enum.Enum):
    PROCEDURE = "procedure"
    WORK_INSTRUCTION = "work_instruction"
    FORM = "form"
    POLICY = "policy"
    MANUAL = "manual"
    RECORD = "record"

class AuditType(str, enum.Enum):
    INTERNAL = "internal"
    EXTERNAL = "external"
    SURVEILLANCE = "surveillance"
    MANAGEMENT_REVIEW = "management_review"

class NonConformityStatus(str, enum.Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    CORRECTIVE_ACTION = "corrective_action"
    VERIFICATION = "verification"
    CLOSED = "closed"

class NonConformitySeverity(str, enum.Enum):
    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"

class ChangeRequestStatus(str, enum.Enum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    IMPLEMENTED = "implemented"



class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    document_number = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    document_type = Column(SQLEnum(DocumentType), nullable=False)
    version = Column(String(20), default="1.0")
    status = Column(SQLEnum(DocumentStatus), default=DocumentStatus.DRAFT)
    description = Column(Text)
    content = Column(Text)
    file_path = Column(String(500))
    
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    approved_by_id = Column(Integer, ForeignKey("users.id"))
    
    effective_date = Column(Date)
    review_date = Column(Date)
    approval_date = Column(Date)
    
    iso_clause = Column(String(20))  # e.g., "6.2", "7.5"
    keywords = Column(String(500))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    created_by = relationship("User", foreign_keys=[created_by_id], back_populates="documents_created")
    approved_by = relationship("User", foreign_keys=[approved_by_id], back_populates="documents_approved")
    revisions = relationship("DocumentRevision", back_populates="document", cascade="all, delete-orphan")

class DocumentRevision(Base):
    __tablename__ = "document_revisions"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    version = Column(String(20), nullable=False)
    changes_summary = Column(Text)
    revised_by_id = Column(Integer, ForeignKey("users.id"))
    revision_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    document = relationship("Document", back_populates="revisions")

class Audit(Base):
    __tablename__ = "audits"

    id = Column(Integer, primary_key=True, index=True)
    audit_number = Column(String(50), unique=True, index=True, nullable=False)
    audit_type = Column(SQLEnum(AuditType), nullable=False)
    title = Column(String(200), nullable=False)
    scope = Column(Text)
    
    lead_auditor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    audit_team = Column(JSON)  # List of auditor IDs
    
    planned_date = Column(Date)
    actual_date = Column(Date)
    
    areas_audited = Column(JSON)  # List of departments/processes
    iso_clauses = Column(JSON)  # List of ISO clauses checked
    
    findings_summary = Column(Text)
    recommendations = Column(Text)
    
    status = Column(String(50), default="planned")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    lead_auditor = relationship("User", backref="audits_led", foreign_keys=[lead_auditor_id])
    lead_auditor = relationship("User", back_populates="audit_assignments")
    findings = relationship("AuditFinding", back_populates="audit", cascade="all, delete-orphan")

class AuditFinding(Base):
    __tablename__ = "audit_findings"

    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(Integer, ForeignKey("audits.id"), nullable=False)
    
    finding_number = Column(String(50))
    iso_clause = Column(String(20))
    finding_type = Column(String(50))  # conformity, non-conformity, observation, OFI
    severity = Column(SQLEnum(NonConformitySeverity))
    
    description = Column(Text, nullable=False)
    evidence = Column(Text)
    requirement = Column(Text)
    
    area = Column(String(100))
    responsible_person = Column(String(100))
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    audit = relationship("Audit", back_populates="findings")

class NonConformity(Base):
    __tablename__ = "non_conformities"

    id = Column(Integer, primary_key=True, index=True)
    nc_number = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    
    severity = Column(SQLEnum(NonConformitySeverity), nullable=False)
    status = Column(SQLEnum(NonConformityStatus), default=NonConformityStatus.OPEN)
    
    source = Column(String(100))  # audit, customer complaint, internal
    department = Column(String(100))
    process = Column(String(100))
    
    detected_date = Column(Date, nullable=False)
    detected_by_id = Column(Integer, ForeignKey("users.id"))
    
    responsible_person_id = Column(Integer, ForeignKey("users.id"))
    
    root_cause_analysis = Column(Text)
    corrective_action = Column(Text)
    preventive_action = Column(Text)
    
    target_closure_date = Column(Date)
    actual_closure_date = Column(Date)
    
    verification_notes = Column(Text)
    effectiveness_review = Column(Text)
    effectiveness_review_date = Column(Date)
    
    iso_clause = Column(String(20))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    attachments = relationship("NCAttachment", back_populates="non_conformity", cascade="all, delete-orphan")

class NCAttachment(Base):
    __tablename__ = "nc_attachments"

    id = Column(Integer, primary_key=True, index=True)
    nc_id = Column(Integer, ForeignKey("non_conformities.id"), nullable=False)
    file_name = Column(String(200), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50))
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    non_conformity = relationship("NonConformity", back_populates="attachments")

class ChangeRequest(Base):
    __tablename__ = "change_requests"

    id = Column(Integer, primary_key=True, index=True)
    request_number = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    justification = Column(Text, nullable=False)
    
    requested_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SQLEnum(ChangeRequestStatus), default=ChangeRequestStatus.SUBMITTED)
    
    change_type = Column(String(100))  # document, process, equipment, system
    affected_areas = Column(JSON)
    affected_documents = Column(JSON)
    
    impact_assessment = Column(Text)
    risk_assessment = Column(Text)
    
    implementation_plan = Column(Text)
    implementation_date = Column(Date)
    
    reviewed_by_id = Column(Integer, ForeignKey("users.id"))
    approved_by_id = Column(Integer, ForeignKey("users.id"))
    
    review_notes = Column(Text)
    approval_notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CompetencyRecord(Base):
    __tablename__ = "competency_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    competency_area = Column(String(200), nullable=False)
    description = Column(Text)
    
    required_level = Column(String(50))  # basic, intermediate, advanced, expert
    current_level = Column(String(50))
    
    assessment_date = Column(Date)
    assessor = Column(String(100))
    
    evidence = Column(Text)
    
    valid_until = Column(Date)
    
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="competencies")

class ManagementReview(Base):
    __tablename__ = "management_reviews"

    id = Column(Integer, primary_key=True, index=True)
    review_number = Column(String(50), unique=True, index=True, nullable=False)
    review_date = Column(Date, nullable=False)
    
    attendees = Column(JSON)  # List of attendee names/IDs
    
    # Review inputs (ISO 17025 Clause 8.9)
    policy_adequacy = Column(Text)
    changes_affecting_qms = Column(Text)
    previous_review_status = Column(Text)
    recent_audits_results = Column(Text)
    corrective_actions_status = Column(Text)
    assessments_external_bodies = Column(Text)
    workload_resource_adequacy = Column(Text)
    process_effectiveness = Column(Text)
    customer_feedback = Column(Text)
    complaints_status = Column(Text)
    improvement_effectiveness = Column(Text)
    risks_opportunities = Column(Text)
    
    # Review outputs (ISO 17025 Clause 8.9)
    decisions_actions = Column(Text)
    improvements_needed = Column(Text)
    resource_requirements = Column(Text)
    quality_objectives = Column(Text)
    
    action_items = Column(JSON)  # List of action items with responsibilities
    
    next_review_date = Column(Date)
    
    minutes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class RiskOpportunity(Base):
    __tablename__ = "risks_opportunities"

    id = Column(Integer, primary_key=True, index=True)
    reference_number = Column(String(50), unique=True, index=True, nullable=False)
    
    type = Column(String(50))  # risk or opportunity
    category = Column(String(100))  # technical, operational, financial, reputational
    
    description = Column(Text, nullable=False)
    context = Column(Text)
    
    likelihood = Column(Integer)  # 1-5 scale
    impact = Column(Integer)  # 1-5 scale
    risk_level = Column(Integer)  # likelihood * impact
    
    mitigation_strategy = Column(Text)
    action_plan = Column(Text)
    responsible_person_id = Column(Integer, ForeignKey("users.id"))
    
    target_date = Column(Date)
    status = Column(String(50))  # identified, mitigating, closed
    
    residual_likelihood = Column(Integer)
    residual_impact = Column(Integer)
    residual_risk_level = Column(Integer)
    
    review_date = Column(Date)
    iso_clause = Column(String(20))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CustomerFeedback(Base):
    __tablename__ = "customer_feedback"

    id = Column(Integer, primary_key=True, index=True)
    feedback_number = Column(String(50), unique=True, index=True, nullable=False)
    
    customer_name = Column(String(200), nullable=False)
    contact_person = Column(String(100))
    contact_email = Column(String(100))
    
    feedback_type = Column(String(50))  # complaint, compliment, suggestion
    feedback_date = Column(Date, nullable=False)
    
    service_test = Column(String(200))
    description = Column(Text, nullable=False)
    
    severity = Column(String(50))
    
    investigation = Column(Text)
    root_cause = Column(Text)
    corrective_action = Column(Text)
    
    responsible_person_id = Column(Integer, ForeignKey("users.id"))
    
    response_date = Column(Date)
    response_text = Column(Text)
    
    status = Column(String(50))  # open, investigating, resolved, closed
    
    closure_date = Column(Date)
    customer_satisfaction = Column(String(50))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class QualityObjective(Base):
    __tablename__ = "quality_objectives"

    id = Column(Integer, primary_key=True, index=True)
    objective_number = Column(String(50), unique=True, index=True, nullable=False)
    
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    
    iso_clause = Column(String(20))
    strategic_goal = Column(String(200))
    
    measurable_target = Column(String(200), nullable=False)
    measurement_method = Column(Text)
    
    responsible_person_id = Column(Integer, ForeignKey("users.id"))
    
    start_date = Column(Date)
    target_date = Column(Date)
    
    status = Column(String(50))  # planning, in_progress, achieved, not_achieved
    
    progress_notes = Column(Text)
    current_value = Column(String(100))
    
    review_frequency = Column(String(50))  # monthly, quarterly, annually
    last_review_date = Column(Date)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
