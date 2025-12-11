from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Enum, Float, Date
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class TrainingStatus(str, enum.Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    employee_id = Column(String, unique=True, index=True)
    position = Column(String)
    department = Column(String)
    manager_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    hire_date = Column(Date)
    salary = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="employees", foreign_keys=[user_id])
    manager = relationship("Employee", remote_side=[id], foreign_keys=[manager_id])
    training_enrollments = relationship("TrainingEnrollment", back_populates="employee")
    performance_reviews = relationship("PerformanceReview", back_populates="employee")
    attendance = relationship("Attendance", back_populates="employee")


class Training(Base):
    __tablename__ = "trainings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    category = Column(String)
    trainer_id = Column(Integer, ForeignKey("users.id"))
    start_date = Column(Date)
    end_date = Column(Date)
    duration_hours = Column(Float)
    max_participants = Column(Integer, default=50)
    location = Column(String, nullable=True)
    is_mandatory = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    created_by_user = relationship("User", back_populates="trainings", foreign_keys=[trainer_id])
    enrollments = relationship("TrainingEnrollment", back_populates="training", cascade="all, delete-orphan")
    completions = relationship("TrainingCompletion", back_populates="training", cascade="all, delete-orphan")


class TrainingEnrollment(Base):
    __tablename__ = "training_enrollments"

    id = Column(Integer, primary_key=True, index=True)
    training_id = Column(Integer, ForeignKey("trainings.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    employee_id = Column(Integer, ForeignKey("employees.id"))
    status = Column(Enum(TrainingStatus), default=TrainingStatus.NOT_STARTED)
    enrollment_date = Column(DateTime, default=datetime.utcnow)
    completion_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    training = relationship("Training", back_populates="enrollments")
    user = relationship("User", back_populates="training_enrollments")
    employee = relationship("Employee", back_populates="training_enrollments")


class TrainingCompletion(Base):
    __tablename__ = "training_completions"

    id = Column(Integer, primary_key=True, index=True)
    training_id = Column(Integer, ForeignKey("trainings.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    completion_date = Column(DateTime, default=datetime.utcnow)
    score = Column(Float, nullable=True)
    certificate_url = Column(String, nullable=True)
    feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    training = relationship("Training", back_populates="completions")
    user = relationship("User", back_populates="training_completions")


class PerformanceReview(Base):
    __tablename__ = "performance_reviews"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    reviewer_id = Column(Integer, ForeignKey("users.id"))
    rating = Column(Float)
    comments = Column(Text, nullable=True)
    review_date = Column(Date)
    next_review_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    employee = relationship("Employee", back_populates="performance_reviews")
    reviewer = relationship("User")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    attendance_date = Column(Date, index=True)
    status = Column(String)  # present, absent, late, half_day
    hours_worked = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    employee = relationship("Employee", back_populates="attendance")
