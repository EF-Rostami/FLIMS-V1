from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from app.database import get_db
from app.models import PerformanceReview, Attendance, User, Employee
from app.schemas import (
    PerformanceReviewCreate, PerformanceReviewResponse, PerformanceReviewUpdate,
    AttendanceCreate, AttendanceResponse, AttendanceUpdate
)
from app.dependencies import get_hr_user, get_manager_user, get_current_user

router = APIRouter(tags=["HR"])



# Performance Review Routes
@router.post("/api/performance-reviews", response_model=PerformanceReviewResponse)
def create_performance_review(
    review: PerformanceReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_manager_user)
):
    # Verify employee exists
    employee = db.query(Employee).filter(Employee.id == review.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Verify reviewer exists
    reviewer = db.query(User).filter(User.id == review.reviewer_id).first()
    if not reviewer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reviewer not found"
        )
    
    db_review = PerformanceReview(**review.model_dump())
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    
    return db_review


@router.get("/api/performance-reviews/employee/{employee_id}", response_model=List[PerformanceReviewResponse])
def get_employee_reviews(
    employee_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_manager_user)
):
    return db.query(PerformanceReview).filter(
        PerformanceReview.employee_id == employee_id
    ).offset(skip).limit(limit).all()


@router.get("/api/performance-reviews/{review_id}", response_model=PerformanceReviewResponse)
def get_performance_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_manager_user)
):
    review = db.query(PerformanceReview).filter(PerformanceReview.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    return review


@router.put("/api/performance-reviews/{review_id}", response_model=PerformanceReviewResponse)
def update_performance_review(
    review_id: int,
    review_update: PerformanceReviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_manager_user)
):
    review = db.query(PerformanceReview).filter(PerformanceReview.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    update_data = review_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(review, key, value)
    
    db.commit()
    db.refresh(review)
    
    return review


@router.delete("/api/performance-reviews/{review_id}")
def delete_performance_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    review = db.query(PerformanceReview).filter(PerformanceReview.id == review_id).first()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    db.delete(review)
    db.commit()
    
    return {"message": "Review deleted successfully"}


# Attendance Routes
@router.post("/api/attendance", response_model=AttendanceResponse)
def record_attendance(
    attendance: AttendanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    # Verify employee exists
    employee = db.query(Employee).filter(Employee.id == attendance.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Check if attendance already recorded for this date
    existing = db.query(Attendance).filter(
        (Attendance.employee_id == attendance.employee_id) &
        (Attendance.attendance_date == attendance.attendance_date)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Attendance already recorded for this date"
        )
    
    db_attendance = Attendance(**attendance.model_dump())
    db.add(db_attendance)
    db.commit()
    db.refresh(db_attendance)
    
    return db_attendance


@router.get("/api/attendance/employee/{employee_id}", response_model=List[AttendanceResponse])
def get_employee_attendance(
    employee_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(30, ge=1, le=365),
    from_date: date = Query(None),
    to_date: date = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    query = db.query(Attendance).filter(Attendance.employee_id == employee_id)
    
    if from_date:
        query = query.filter(Attendance.attendance_date >= from_date)
    
    if to_date:
        query = query.filter(Attendance.attendance_date <= to_date)
    
    return query.offset(skip).limit(limit).all()


@router.get("/api/attendance/{attendance_id}", response_model=AttendanceResponse)
def get_attendance(
    attendance_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance record not found"
        )
    
    return attendance


@router.put("/api/attendance/{attendance_id}", response_model=AttendanceResponse)
def update_attendance(
    attendance_id: int,
    attendance_update: AttendanceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance record not found"
        )
    
    update_data = attendance_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(attendance, key, value)
    
    db.commit()
    db.refresh(attendance)
    
    return attendance


@router.delete("/api/attendance/{attendance_id}")
def delete_attendance(
    attendance_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance record not found"
        )
    
    db.delete(attendance)
    db.commit()
    
    return {"message": "Attendance deleted successfully"}


@router.get("/api/attendance/report/summary")
def get_attendance_summary(
    employee_id: int = Query(None),
    from_date: date = Query(None),
    to_date: date = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_hr_user)
):
    query = db.query(Attendance)
    
    if employee_id:
        query = query.filter(Attendance.employee_id == employee_id)
    
    if from_date:
        query = query.filter(Attendance.attendance_date >= from_date)
    
    if to_date:
        query = query.filter(Attendance.attendance_date <= to_date)
    
    records = query.all()
    
    summary = {
        "total_records": len(records),
        "present": len([r for r in records if r.status == "present"]),
        "absent": len([r for r in records if r.status == "absent"]),
        "late": len([r for r in records if r.status == "late"]),
        "half_day": len([r for r in records if r.status == "half_day"])
    }
    
    return summary
