from app.database import Base
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey, Enum, Boolean, Date
from sqlalchemy.orm import relationship
from datetime import datetime
import enum


class EquipmentStatus(str, enum.Enum):
    OPERATIONAL = "operational"
    UNDER_MAINTENANCE = "under_maintenance"
    CALIBRATION_DUE = "calibration_due"
    OUT_OF_SERVICE = "out_of_service"
    RESERVED = "reserved"

class CalibrationStatus(str, enum.Enum):
    PASSED = "passed"
    FAILED = "failed"
    PENDING = "pending"

class MaintenanceType(str, enum.Enum):
    PREVENTIVE = "preventive"
    CORRECTIVE = "corrective"
    PREDICTIVE = "predictive"

class MaintenanceStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    manufacturer = Column(String(100))
    model = Column(String(100))
    serial_number = Column(String(100), unique=True)
    category = Column(String(50))  # Analytical, Measuring, Testing, etc.
    location = Column(String(100))
    purchase_date = Column(Date)
    warranty_expiry = Column(Date)
    status = Column(Enum(EquipmentStatus), default=EquipmentStatus.OPERATIONAL)
    
    # Calibration settings
    calibration_frequency_days = Column(Integer, default=365)
    last_calibration_date = Column(Date)
    next_calibration_date = Column(Date)
    
    # Maintenance settings
    maintenance_frequency_days = Column(Integer, default=180)
    last_maintenance_date = Column(Date)
    next_maintenance_date = Column(Date)
    
    # Intermediate check settings
    intermediate_check_frequency_days = Column(Integer, default=90)
    last_intermediate_check_date = Column(Date)
    next_intermediate_check_date = Column(Date)
    
    specifications = Column(Text)
    notes = Column(Text)
    is_active = Column(Boolean, default=True)
    
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    creator = relationship("User", back_populates="equipment_created")
    calibrations = relationship("Calibration", back_populates="equipment", cascade="all, delete-orphan")
    maintenances = relationship("Maintenance", back_populates="equipment", cascade="all, delete-orphan")
    intermediate_checks = relationship("IntermediateCheck", back_populates="equipment", cascade="all, delete-orphan")
    # uncertainty_budgets = relationship("UncertaintyBudget", back_populates="equipment")


class Calibration(Base):
    __tablename__ = "calibrations"

    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"), nullable=False)
    calibration_date = Column(Date, nullable=False)
    due_date = Column(Date)
    next_calibration_date = Column(Date)
    
    performed_by = Column(Integer, ForeignKey("users.id"))
    external_provider = Column(String(200))  # If calibrated by external lab
    certificate_number = Column(String(100))
    
    status = Column(Enum(CalibrationStatus), default=CalibrationStatus.PENDING)
    
    # Calibration results
    standard_used = Column(String(200))
    measurement_uncertainty = Column(String(100))
    temperature = Column(Float)
    humidity = Column(Float)
    
    results = Column(Text)  # JSON or detailed results
    deviations = Column(Text)
    corrections_applied = Column(Text)
    
    certificate_file_path = Column(String(500))
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    equipment = relationship("Equipment", back_populates="calibrations")
    performed_by_user = relationship("User", back_populates="calibrations")

class Maintenance(Base):
    __tablename__ = "maintenances"

    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"), nullable=False)
    maintenance_type = Column(Enum(MaintenanceType), nullable=False)
    status = Column(Enum(MaintenanceStatus), default=MaintenanceStatus.SCHEDULED)
    
    scheduled_date = Column(Date, nullable=False)
    start_date = Column(DateTime)
    completion_date = Column(DateTime)
    next_maintenance_date = Column(Date)
    
    performed_by = Column(Integer, ForeignKey("users.id"))
    external_provider = Column(String(200))
    
    description = Column(Text, nullable=False)
    work_performed = Column(Text)
    parts_replaced = Column(Text)
    cost = Column(Float)
    
    downtime_hours = Column(Float)
    
    findings = Column(Text)
    recommendations = Column(Text)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    equipment = relationship("Equipment", back_populates="maintenances")
    performed_by_user = relationship("User", back_populates="maintenances")

class IntermediateCheck(Base):
    __tablename__ = "intermediate_checks"

    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"), nullable=False)
    check_date = Column(Date, nullable=False)
    next_check_date = Column(Date)
    
    performed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Check results
    functional_test_passed = Column(Boolean)
    accuracy_check_passed = Column(Boolean)
    visual_inspection_passed = Column(Boolean)
    overall_status = Column(Enum(CalibrationStatus), default=CalibrationStatus.PENDING)
    
    # Measurements
    reference_value = Column(Float)
    measured_value = Column(Float)
    deviation = Column(Float)
    acceptable_range = Column(String(50))
    
    findings = Column(Text)
    corrective_actions = Column(Text)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    equipment = relationship("Equipment", back_populates="intermediate_checks")
    performed_by_user = relationship("User", back_populates="intermediate_checks")


