from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date, timedelta
from app.database import get_db
from app.models import IntermediateCheck, Equipment, User
from app.schemas import IntermediateCheckCreate, IntermediateCheck as IntermediateCheckSchema, IntermediateCheckUpdate
from app.dependencies import get_current_active_user

router = APIRouter(prefix="/api/intermediate-checks", tags=["Intermediate Checks"])

@router.get("/", response_model=List[IntermediateCheckSchema])
def get_all_intermediate_checks(
    skip: int = 0,
    limit: int = 100,
    equipment_id: int = None,
    status_filter: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(IntermediateCheck)
    
    if equipment_id:
        query = query.filter(IntermediateCheck.equipment_id == equipment_id)
    if status_filter:
        query = query.filter(IntermediateCheck.overall_status == status_filter)
    
    checks = query.order_by(IntermediateCheck.check_date.desc()).offset(skip).limit(limit).all()
    return checks

@router.get("/{check_id}", response_model=IntermediateCheckSchema)
def get_intermediate_check(
    check_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    check = db.query(IntermediateCheck).filter(IntermediateCheck.id == check_id).first()
    if not check:
        raise HTTPException(status_code=404, detail="Intermediate check not found")
    return check

@router.post("/", response_model=IntermediateCheckSchema, status_code=status.HTTP_201_CREATED)
def create_intermediate_check(
    check: IntermediateCheckCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Verify equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == check.equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    # Create intermediate check record
    db_check = IntermediateCheck(
        **check.model_dump(),
        performed_by=current_user.id
    )
    
    # Update equipment last and next check dates
    equipment.last_intermediate_check_date = check.check_date
    if check.next_check_date:
        equipment.next_intermediate_check_date = check.next_check_date
    else:
        equipment.next_intermediate_check_date = check.check_date + timedelta(days=equipment.intermediate_check_frequency_days)
    
    # Update equipment status based on check status
    if check.overall_status == "failed":
        equipment.status = "out_of_service"
    elif check.overall_status == "passed" and equipment.status == "out_of_service":
        equipment.status = "operational"
    
    db.add(db_check)
    db.commit()
    db.refresh(db_check)
    return db_check

@router.put("/{check_id}", response_model=IntermediateCheckSchema)
def update_intermediate_check(
    check_id: int,
    check_update: IntermediateCheckUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_check = db.query(IntermediateCheck).filter(IntermediateCheck.id == check_id).first()
    if not db_check:
        raise HTTPException(status_code=404, detail="Intermediate check not found")
    
    update_data = check_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_check, key, value)
    
    # Update equipment dates if changed
    if "check_date" in update_data or "next_check_date" in update_data:
        equipment = db.query(Equipment).filter(Equipment.id == db_check.equipment_id).first()
        if "check_date" in update_data:
            equipment.last_intermediate_check_date = db_check.check_date
        if "next_check_date" in update_data and db_check.next_check_date:
            equipment.next_intermediate_check_date = db_check.next_check_date
    
    db.commit()
    db.refresh(db_check)
    return db_check

@router.delete("/{check_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_intermediate_check(
    check_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_check = db.query(IntermediateCheck).filter(IntermediateCheck.id == check_id).first()
    if not db_check:
        raise HTTPException(status_code=404, detail="Intermediate check not found")
    
    db.delete(db_check)
    db.commit()
    return None

@router.get("/equipment/{equipment_id}/history", response_model=List[IntermediateCheckSchema])
def get_equipment_check_history(
    equipment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    checks = db.query(IntermediateCheck).filter(
        IntermediateCheck.equipment_id == equipment_id
    ).order_by(IntermediateCheck.check_date.desc()).all()
    return checks
