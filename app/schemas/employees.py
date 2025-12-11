from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime, date
from typing import Optional, List
from app.models import TrainingStatus


class EmployeeBase(BaseModel):
    employee_id: str
    position: str
    department: str
    hire_date: date
    salary: Optional[float] = None
    manager_id: Optional[int] = None


class EmployeeCreate(EmployeeBase):
    user_id: int


class EmployeeUpdate(BaseModel):
    position: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[float] = None
    manager_id: Optional[int] = None


class EmployeeResponse(EmployeeBase):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes = True)


class TrainingBase(BaseModel):
    title: str
    description: Optional[str] = None
    category: str
    start_date: date
    end_date: date
    duration_hours: float
    max_participants: int = 50
    location: Optional[str] = None
    is_mandatory: bool = False


class TrainingCreate(TrainingBase):
    trainer_id: int


class TrainingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    duration_hours: Optional[float] = None
    max_participants: Optional[int] = None
    location: Optional[str] = None
    is_mandatory: Optional[bool] = None


class TrainingResponse(TrainingBase):
    id: int
    trainer_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes = True)


class TrainingEnrollmentBase(BaseModel):
    
    user_id: int
    employee_id: int
    status: TrainingStatus = TrainingStatus.IN_PROGRESS


class TrainingEnrollmentCreate(TrainingEnrollmentBase):
    pass


class TrainingEnrollmentUpdate(BaseModel):
    status: Optional[TrainingStatus] = None


class TrainingEnrollmentResponse(TrainingEnrollmentBase):
    id: int
    training_id: int
    enrollment_date: datetime

    model_config = ConfigDict(from_attributes = True)


class TrainingCompletionBase(BaseModel):
    training_id: int
    user_id: int
    score: Optional[float] = None
    feedback: Optional[str] = None


class TrainingCompletionCreate(TrainingCompletionBase):
    pass


class TrainingCompletionResponse(TrainingCompletionBase):
    id: int
    completion_date: datetime
    certificate_url: Optional[str] = None

    model_config = ConfigDict(from_attributes = True)



class PerformanceReviewBase(BaseModel):
    employee_id: int
    reviewer_id: int
    rating: float
    comments: Optional[str] = None
    review_date: date
    next_review_date: Optional[date] = None


class PerformanceReviewCreate(PerformanceReviewBase):
    pass


class PerformanceReviewUpdate(BaseModel):
    rating: Optional[float] = None
    comments: Optional[str] = None


class PerformanceReviewResponse(PerformanceReviewBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes = True)



class AttendanceBase(BaseModel):
    employee_id: int
    attendance_date: date
    status: str
    hours_worked: Optional[float] = None
    notes: Optional[str] = None


class AttendanceCreate(AttendanceBase):
    pass


class AttendanceUpdate(BaseModel):
    status: Optional[str] = None
    hours_worked: Optional[float] = None
    notes: Optional[str] = None


class AttendanceResponse(AttendanceBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes = True)


class LoginRequest(BaseModel):
    username: str
    password: str

