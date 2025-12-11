# ============================================================
# schemas/__init__.py
# ============================================================
from app.schemas.user import UserCreate, UserResponse, UserInfoResponse, ConfigDict
from app.schemas.auth import Token, UserLogin, RefreshTokenRequest, SessionInfo
from app.schemas.equipment import (
    EquipmentStatusEnum,
    CalibrationStatusEnum,
    MaintenanceTypeEnum,
    MaintenanceStatusEnum,
    
    EquipmentBase,
    EquipmentCreate,
    EquipmentUpdate,
    Equipment,

    CalibrationBase,
    CalibrationCreate,
    CalibrationUpdate,
    Calibration,

    MaintenanceBase,
    MaintenanceCreate,
    MaintenanceUpdate,
    Maintenance,

    IntermediateCheckBase,
    IntermediateCheckCreate,
    IntermediateCheckUpdate,
    IntermediateCheck,

    EquipmentStats,
    UpcomingActivity,
)

from app.schemas.employees import (
    EmployeeBase,
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeResponse,

    TrainingBase,
    TrainingCreate,
    TrainingUpdate,
    TrainingResponse,

    TrainingEnrollmentBase,
    TrainingEnrollmentCreate,
    TrainingEnrollmentUpdate,
    TrainingEnrollmentResponse,

    TrainingCompletionBase,
    TrainingCompletionCreate,
    TrainingCompletionResponse,

    PerformanceReviewBase,
    PerformanceReviewCreate,
    PerformanceReviewUpdate,
    PerformanceReviewResponse,

    AttendanceBase,
    AttendanceCreate,
    AttendanceUpdate,
    AttendanceResponse,

)

from app.schemas.documents import (
    DocumentBase,
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    DocumentRevisionCreate,
    DocumentRevisionResponse,
)

from app.schemas.audits import (
    AuditBase,
    AuditCreate,
    AuditUpdate,
    AuditResponse,
    AuditFindingCreate,
    AuditFindingResponse,
)

from app.schemas.nonconformities import (
    NonConformityBase,
    NonConformityCreate,
    NonConformityUpdate,
    NonConformityResponse,
)

from app.schemas.change_requests import (
    ChangeRequestBase,
    ChangeRequestCreate,
    ChangeRequestUpdate,
    ChangeRequestResponse,
)

from app.schemas.trainings_qms import (
    TrainingRecordBase,
    TrainingRecordCreate,
    TrainingRecordUpdate,
    TrainingRecordResponse,
    CompetencyRecordBase,
    CompetencyRecordCreate,
    CompetencyRecordResponse,
)

from app.schemas.management_reviews import (
    ManagementReviewBase,
    ManagementReviewCreate,
    ManagementReviewUpdate,
    ManagementReviewResponse,
)

from app.schemas.risks import (
    RiskOpportunityBase,
    RiskOpportunityCreate,
    RiskOpportunityUpdate,
    RiskOpportunityResponse,
)

from app.schemas.customer_feedback import (
    CustomerFeedbackBase,
    CustomerFeedbackCreate,
    CustomerFeedbackUpdate,
    CustomerFeedbackResponse,
)

from app.schemas.quality_objectives import (
    QualityObjectiveBase,
    QualityObjectiveCreate,
    QualityObjectiveUpdate,
    QualityObjectiveResponse,
)

from app.schemas.calibration_qms import (
    CalibrationScheduleBase,
    CalibrationScheduleCreate,
    CalibrationScheduleUpdate,
    CalibrationScheduleResponse,
)

from app.schemas.qms_dashboard import DashboardStats

from app.schemas.orgchart import (
    EmployeeDetail, 
    EmployeePositionCreate, 
    EmployeePositionResponse,
    DepartmentBase,
    DepartmentCreate,
    DepartmentResponse,
    PositionBase,
    PositionCreate,
    PositionNode,
    PositionResponse,
    OrgChartResponse,
)



__all__ = [
    # User & Auth
    "UserCreate", "UserResponse", "UserInfoResponse", "ConfigDict",
    "Token", "UserLogin", "RefreshTokenRequest", "SessionInfo",
    #Equipment
    "EquipmentStatusEnum",
    "CalibrationStatusEnum",
    "MaintenanceTypeEnum",
    "MaintenanceStatusEnum",
    
    "EquipmentBase",
    "EquipmentCreate",
    "EquipmentUpdate",
    "Equipment",

    "CalibrationBase",
    "CalibrationCreate",
    "CalibrationUpdate",
    "Calibration",

    "MaintenanceBase",
    "MaintenanceCreate",
    "MaintenanceUpdate",
    "Maintenance",

    "IntermediateCheckBase",
    "IntermediateCheckCreate",
    "IntermediateCheckUpdate",
    "IntermediateCheck",

    "EquipmentStats",
    "UpcomingActivity",

    #Employees
    "EmployeeBase",
    "EmployeeCreate",
    "EmployeeUpdate",
    "EmployeeResponse",

    "TrainingBase",
    "TrainingCreate",
    "TrainingUpdate",
    "TrainingResponse",

    "TrainingEnrollmentBase",
    "TrainingEnrollmentCreate",
    "TrainingEnrollmentUpdate",
    "TrainingEnrollmentResponse",

    "TrainingCompletionBase",
    "TrainingCompletionCreate",
    "TrainingCompletionResponse",

    "PerformanceReviewBase",
    "PerformanceReviewCreate",
    "PerformanceReviewUpdate",
    "PerformanceReviewResponse",

    "AttendanceBase",
    "AttendanceCreate",
    "AttendanceUpdate",
    "AttendanceResponse",


# Documents
    "DocumentBase",
    "DocumentCreate",
    "DocumentUpdate",
    "DocumentResponse",
    "DocumentRevisionCreate",
    "DocumentRevisionResponse",

    # Audits
    "AuditBase",
    "AuditCreate",
    "AuditUpdate",
    "AuditResponse",
    "AuditFindingCreate",
    "AuditFindingResponse",

    # Non-Conformities
    "NonConformityBase",
    "NonConformityCreate",
    "NonConformityUpdate",
    "NonConformityResponse",

    # Change Requests
    "ChangeRequestBase",
    "ChangeRequestCreate",
    "ChangeRequestUpdate",
    "ChangeRequestResponse",

    # Training & Competency
    "TrainingRecordBase",
    "TrainingRecordCreate",
    "TrainingRecordUpdate",
    "TrainingRecordResponse",
    "CompetencyRecordBase",
    "CompetencyRecordCreate",
    "CompetencyRecordResponse",

    # Management Review
    "ManagementReviewBase",
    "ManagementReviewCreate",
    "ManagementReviewUpdate",
    "ManagementReviewResponse",

    # Risk & Opportunity
    "RiskOpportunityBase",
    "RiskOpportunityCreate",
    "RiskOpportunityUpdate",
    "RiskOpportunityResponse",

    # Customer Feedback
    "CustomerFeedbackBase",
    "CustomerFeedbackCreate",
    "CustomerFeedbackUpdate",
    "CustomerFeedbackResponse",

    # Quality Objectives
    "QualityObjectiveBase",
    "QualityObjectiveCreate",
    "QualityObjectiveUpdate",
    "QualityObjectiveResponse",

    # Calibration
    "CalibrationScheduleBase",
    "CalibrationScheduleCreate",
    "CalibrationScheduleUpdate",
    "CalibrationScheduleResponse",

    # Dashboard
    "DashboardStats",

    #Orgchart
    "EmployeeDetail", 
    "EmployeePositionCreate", 
    "EmployeePositionResponse",
    "DepartmentBase",
    "DepartmentCreate",
    "DepartmentResponse",
    "PositionBase",
    "PositionCreate",
    "PositionNode",
    "PositionResponse",
    "OrgChartResponse",

    
]
