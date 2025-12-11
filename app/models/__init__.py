from app.database import Base
from app.models.auth import RefreshToken, TokenBlacklist, User, Role, RoleUser, RoleType
from app.models.equipment import Equipment, Calibration, Maintenance, IntermediateCheck
from app.models.employees import Employee, Training, TrainingCompletion, TrainingEnrollment, TrainingStatus, PerformanceReview, Attendance
from app.models.qms import (
    Document,
    DocumentRevision,
    Audit,
    AuditFinding,
    NonConformity,
    NCAttachment,
    ChangeRequest,
    CompetencyRecord,
    ManagementReview,
    RiskOpportunity,
    CustomerFeedback,
    QualityObjective,
    
    # Enums
    DocumentStatus,
    DocumentType,
    AuditType,
    NonConformityStatus,
    NonConformitySeverity,
    ChangeRequestStatus,
    
)

from app.models.orgchart import (
    Department,
    Position,
    EmployeePosition,
)



__all__ = [
    "User", "Role", "RoleUser",
    "RefreshToken", "TokenBlacklist", "RoleType",
    #Equipment
    "Equipment", "Calibration", "Maintenance", "IntermediateCheck",
    #Employees
    "Employee", "Training", "TrainingCompletion", "TrainingEnrollment", "TrainingStatus", "PerformanceReview", "Attendance",
    #QMS
    "Document",
    "DocumentRevision",
    "Audit",
    "AuditFinding",
    "NonConformity",
    "NCAttachment",
    "ChangeRequest",
    "CompetencyRecord",
    "ManagementReview",
    "RiskOpportunity",
    "CustomerFeedback",
    "QualityObjective",
    "DocumentStatus",
    "DocumentType",
    "AuditType",
    "NonConformityStatus",
    "NonConformitySeverity",
    "ChangeRequestStatus",
    # Orgchart
    "Department",
    "Position",
    "EmployeePosition",

   

]