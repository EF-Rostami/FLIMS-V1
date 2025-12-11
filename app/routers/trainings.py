from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Training, TrainingEnrollment, TrainingCompletion, User, Employee, TrainingStatus
from app.schemas import (
    TrainingCreate, TrainingResponse, TrainingUpdate,
    TrainingEnrollmentCreate, TrainingEnrollmentResponse, TrainingEnrollmentUpdate,
    TrainingCompletionCreate, TrainingCompletionResponse
)
from app.dependencies import get_current_user, get_hr_user, get_manager_user

router = APIRouter(prefix="/api/trainings", tags=["Trainings"])


@router.post("", response_model=TrainingResponse)
def create_training(
    training: TrainingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    # Verify trainer exists
    trainer = db.query(User).filter(User.id == training.trainer_id).first()
    if not trainer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trainer not found"
        )
    
    db_training = Training(**training.model_dump())
    db.add(db_training)
    db.commit()
    db.refresh(db_training)
    
    return db_training


@router.get("", response_model=List[TrainingResponse])
def list_trainings(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    category: str = Query(None),
    is_mandatory: bool = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Training)
    
    if category:
        query = query.filter(Training.category == category)
    
    if is_mandatory is not None:
        query = query.filter(Training.is_mandatory == is_mandatory)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{training_id}", response_model=TrainingResponse)
def get_training(
    training_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    
    if not training:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training not found"
        )
    
    return training


@router.put("/{training_id}", response_model=TrainingResponse)
def update_training(
    training_id: int,
    training_update: TrainingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    
    if not training:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training not found"
        )
    
    update_data = training_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(training, key, value)
    
    db.commit()
    db.refresh(training)
    
    return training


@router.delete("/{training_id}")
def delete_training(
    training_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    training = db.query(Training).filter(Training.id == training_id).first()
    
    if not training:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training not found"
        )
    
    db.delete(training)
    db.commit()
    
    return {"message": "Training deleted successfully"}


# Training Enrollment Routes
@router.post("/{training_id}/enroll", response_model=TrainingEnrollmentResponse)
def enroll_in_training(
    training_id: int,
    enrollment: TrainingEnrollmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    # Check if training exists
    training = db.query(Training).filter(Training.id == training_id).first()
    if not training:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Training not found"
        )
    
    # Check if already enrolled
    existing = db.query(TrainingEnrollment).filter(
        (TrainingEnrollment.training_id == training_id) &
        (TrainingEnrollment.user_id == enrollment.user_id)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already enrolled in this training"
        )
    
    # Check max participants
    enrolled_count = db.query(TrainingEnrollment).filter(
        TrainingEnrollment.training_id == training_id
    ).count()
    
    if enrolled_count >= training.max_participants:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Training is at maximum capacity"
        )
    
    db_enrollment = TrainingEnrollment(
        training_id=training_id,
        **enrollment.model_dump()
    )
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    
    return db_enrollment


@router.get("/{training_id}/enrollments", response_model=List[TrainingEnrollmentResponse])
def get_training_enrollments(
    training_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    return db.query(TrainingEnrollment).filter(
        TrainingEnrollment.training_id == training_id
    ).all()


@router.put("/enrollments/{enrollment_id}", response_model=TrainingEnrollmentResponse)
def update_enrollment_status(
    enrollment_id: int,
    update: TrainingEnrollmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    enrollment = db.query(TrainingEnrollment).filter(
        TrainingEnrollment.id == enrollment_id
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found"
        )
    
    if update.status:
        enrollment.status = update.status
        if update.status == TrainingStatus.COMPLETED:
            from datetime import datetime
            enrollment.completion_date = datetime.utcnow()
    
    db.commit()
    db.refresh(enrollment)
    
    return enrollment


# Training Completion Routes
@router.post("/{training_id}/complete", response_model=TrainingCompletionResponse)
def mark_training_complete(
    training_id: int,
    completion: TrainingCompletionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    db_completion = TrainingCompletion(**completion.model_dump())
    db.add(db_completion)
    db.commit()
    db.refresh(db_completion)
    
    return db_completion


@router.get("/{training_id}/completions", response_model=List[TrainingCompletionResponse])
def get_training_completions(
    training_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    return db.query(TrainingCompletion).filter(
        TrainingCompletion.training_id == training_id
    ).all()


@router.get("/user/{user_id}/trainings")
def get_user_trainings(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check authorization
    if current_user.id != user_id and current_user.role == "employee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    enrollments = db.query(TrainingEnrollment).filter(
        TrainingEnrollment.user_id == user_id
    ).all()
    
    return enrollments
