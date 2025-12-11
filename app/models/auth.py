from app.database import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
import enum

class RoleType(str, enum.Enum):
    ADMIN = "admin"
    QUALITY_MANAGER = "quality_manager"
    TECHNICAL_MANAGER = "technical_manager"
    TECHNICIAN = "technician"
    REVIEWER = "reviewer"
    VIEWER = "viewer"
    AUDITOR = "auditor"
    CUSTOMER = "customer"
    HR = "hr"
    MANAGER = "manager"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=True)
    firstName = Column(String, nullable=False)
    lastName = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))
    
    roles = relationship("RoleUser", back_populates="user")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
    reset_tokens = relationship("PasswordResetToken", back_populates="user", cascade="all, delete-orphan")

    # Relationships-Equipment
    equipment_created = relationship("Equipment", back_populates="creator")
    calibrations = relationship("Calibration", back_populates="performed_by_user")
    maintenances = relationship("Maintenance", back_populates="performed_by_user")
    intermediate_checks = relationship("IntermediateCheck", back_populates="performed_by_user")

    # Relationships - Employees
    employees = relationship("Employee", back_populates="user", foreign_keys="Employee.user_id")
    trainings = relationship("Training", back_populates="created_by_user")
    training_enrollments = relationship("TrainingEnrollment", back_populates="user")
    training_completions = relationship("TrainingCompletion", back_populates="user")

    # Relationships - Documents
    documents_created = relationship ("Document", foreign_keys="[Document.created_by_id]", back_populates="created_by")
    documents_approved = relationship ("Document", foreign_keys="[Document.approved_by_id]", back_populates="approved_by")

    # Relationship - Audit, CompetencyRecord, orgchart
    audit_assignments = relationship("Audit", back_populates="lead_auditor")
    
    competencies = relationship("CompetencyRecord", back_populates="user")

    position_links = relationship("EmployeePosition", back_populates="user")


class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(SQLEnum(RoleType), unique=True, nullable=False)
    description = Column(String)
    
    users = relationship("RoleUser", back_populates="role")

class RoleUser(Base):
    __tablename__ = "role_users"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    assigned_at = Column(DateTime, default=datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="roles")
    role = relationship("Role", back_populates="users")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String, unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token = Column(Text, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    is_active = Column(Boolean, default=True)
    device_info = Column(String)
    
    user = relationship("User", back_populates="refresh_tokens")

class TokenBlacklist(Base):
    __tablename__ = "token_blacklists"
    
    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String, unique=True, nullable=False, index=True)
    token_type = Column(String, nullable=False)
    blacklisted_at = Column(DateTime, default=datetime.now(timezone.utc))
    expires_at = Column(DateTime(timezone=True), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))

class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, default=False)
    
    user = relationship("User", back_populates="reset_tokens")