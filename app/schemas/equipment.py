from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime, date
from typing import Optional, List
from enum import Enum

# Enums
class EquipmentStatusEnum(str, Enum):
    OPERATIONAL = "operational"
    UNDER_MAINTENANCE = "under_maintenance"
    CALIBRATION_DUE = "calibration_due"
    OUT_OF_SERVICE = "out_of_service"
    RESERVED = "reserved"

class CalibrationStatusEnum(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    PENDING = "pending"

class MaintenanceTypeEnum(str, Enum):
    PREVENTIVE = "preventive"
    CORRECTIVE = "corrective"
    PREDICTIVE = "predictive"

class MaintenanceStatusEnum(str, Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# Equipment Schemas
class EquipmentBase(BaseModel):
    equipment_id: str
    name: str
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    category: Optional[str] = None
    location: Optional[str] = None
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    status: EquipmentStatusEnum = EquipmentStatusEnum.OPERATIONAL
    calibration_frequency_days: int = 365
    maintenance_frequency_days: int = 180
    intermediate_check_frequency_days: int = 90
    specifications: Optional[str] = None
    notes: Optional[str] = None

class EquipmentCreate(EquipmentBase):
    pass

class EquipmentUpdate(BaseModel):
    name: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    category: Optional[str] = None
    location: Optional[str] = None
    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    status: Optional[EquipmentStatusEnum] = None
    calibration_frequency_days: Optional[int] = None
    maintenance_frequency_days: Optional[int] = None
    intermediate_check_frequency_days: Optional[int] = None
    specifications: Optional[str] = None
    notes: Optional[str] = None

class Equipment(EquipmentBase):
    id: int
    last_calibration_date: Optional[date] = None
    next_calibration_date: Optional[date] = None
    last_maintenance_date: Optional[date] = None
    next_maintenance_date: Optional[date] = None
    last_intermediate_check_date: Optional[date] = None
    next_intermediate_check_date: Optional[date] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes = True)


# Calibration Schemas
class CalibrationBase(BaseModel):
    equipment_id: int
    calibration_date: date
    due_date: Optional[date] = None
    next_calibration_date: Optional[date] = None
    external_provider: Optional[str] = None
    certificate_number: Optional[str] = None
    status: CalibrationStatusEnum = CalibrationStatusEnum.PENDING
    standard_used: Optional[str] = None
    measurement_uncertainty: Optional[str] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    results: Optional[str] = None
    deviations: Optional[str] = None
    corrections_applied: Optional[str] = None
    certificate_file_path: Optional[str] = None
    notes: Optional[str] = None

class CalibrationCreate(CalibrationBase):
    pass

class CalibrationUpdate(BaseModel):
    calibration_date: Optional[date] = None
    due_date: Optional[date] = None
    next_calibration_date: Optional[date] = None
    external_provider: Optional[str] = None
    certificate_number: Optional[str] = None
    status: Optional[CalibrationStatusEnum] = None
    standard_used: Optional[str] = None
    measurement_uncertainty: Optional[str] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    results: Optional[str] = None
    deviations: Optional[str] = None
    corrections_applied: Optional[str] = None
    certificate_file_path: Optional[str] = None
    notes: Optional[str] = None

class Calibration(CalibrationBase):
    id: int
    performed_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes = True)


# Maintenance Schemas
class MaintenanceBase(BaseModel):
    equipment_id: int
    maintenance_type: MaintenanceTypeEnum
    status: MaintenanceStatusEnum = MaintenanceStatusEnum.SCHEDULED
    scheduled_date: date
    start_date: Optional[datetime] = None
    completion_date: Optional[datetime] = None
    next_maintenance_date: Optional[date] = None
    external_provider: Optional[str] = None
    description: str
    work_performed: Optional[str] = None
    parts_replaced: Optional[str] = None
    cost: Optional[float] = None
    downtime_hours: Optional[float] = None
    findings: Optional[str] = None
    recommendations: Optional[str] = None
    notes: Optional[str] = None

class MaintenanceCreate(MaintenanceBase):
    pass

class MaintenanceUpdate(BaseModel):
    maintenance_type: Optional[MaintenanceTypeEnum] = None
    status: Optional[MaintenanceStatusEnum] = None
    scheduled_date: Optional[date] = None
    start_date: Optional[datetime] = None
    completion_date: Optional[datetime] = None
    next_maintenance_date: Optional[date] = None
    external_provider: Optional[str] = None
    description: Optional[str] = None
    work_performed: Optional[str] = None
    parts_replaced: Optional[str] = None
    cost: Optional[float] = None
    downtime_hours: Optional[float] = None
    findings: Optional[str] = None
    recommendations: Optional[str] = None
    notes: Optional[str] = None

class Maintenance(MaintenanceBase):
    id: int
    performed_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes = True)


# Intermediate Check Schemas
class IntermediateCheckBase(BaseModel):
    equipment_id: int
    check_date: date
    next_check_date: Optional[date] = None
    functional_test_passed: Optional[bool] = None
    accuracy_check_passed: Optional[bool] = None
    visual_inspection_passed: Optional[bool] = None
    overall_status: CalibrationStatusEnum = CalibrationStatusEnum.PENDING
    reference_value: Optional[float] = None
    measured_value: Optional[float] = None
    deviation: Optional[float] = None
    acceptable_range: Optional[str] = None
    findings: Optional[str] = None
    corrective_actions: Optional[str] = None
    notes: Optional[str] = None

class IntermediateCheckCreate(IntermediateCheckBase):
    pass

class IntermediateCheckUpdate(BaseModel):
    check_date: Optional[date] = None
    next_check_date: Optional[date] = None
    functional_test_passed: Optional[bool] = None
    accuracy_check_passed: Optional[bool] = None
    visual_inspection_passed: Optional[bool] = None
    overall_status: Optional[CalibrationStatusEnum] = None
    reference_value: Optional[float] = None
    measured_value: Optional[float] = None
    deviation: Optional[float] = None
    acceptable_range: Optional[str] = None
    findings: Optional[str] = None
    corrective_actions: Optional[str] = None
    notes: Optional[str] = None

class IntermediateCheck(IntermediateCheckBase):
    id: int
    performed_by: int
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes = True)


# Dashboard/Stats Schemas
class EquipmentStats(BaseModel):
    total_equipment: int
    operational: int
    under_maintenance: int
    calibration_due: int
    out_of_service: int

class UpcomingActivity(BaseModel):
    equipment_id: str
    equipment_name: str
    activity_type: str
    due_date: date
    days_until_due: int
