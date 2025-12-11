from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date, timedelta
from app.database import get_db
from app.models import Calibration, Equipment, User
from app.schemas import CalibrationCreate, Calibration as CalibrationSchema, CalibrationUpdate
from app.dependencies import get_current_active_user

router = APIRouter(prefix="/api/calibrations", tags=["Calibrations"])

@router.get("/", response_model=List[CalibrationSchema])
def get_all_calibrations(
    skip: int = 0,
    limit: int = 100,
    equipment_id: int = None,
    status_filter: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(Calibration)
    
    if equipment_id:
        query = query.filter(Calibration.equipment_id == equipment_id)
    if status_filter:
        query = query.filter(Calibration.status == status_filter)
    
    calibrations = query.order_by(Calibration.calibration_date.desc()).offset(skip).limit(limit).all()
    return calibrations

@router.get("/{calibration_id}", response_model=CalibrationSchema)
def get_calibration(
    calibration_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    calibration = db.query(Calibration).filter(Calibration.id == calibration_id).first()
    if not calibration:
        raise HTTPException(status_code=404, detail="Calibration not found")
    return calibration

@router.post("/", response_model=CalibrationSchema, status_code=status.HTTP_201_CREATED)
def create_calibration(
    calibration: CalibrationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Verify equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == calibration.equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    # Create calibration record
    db_calibration = Calibration(
        **calibration.model_dump(),
        performed_by=current_user.id
    )
    
    # Update equipment last and next calibration dates
    equipment.last_calibration_date = calibration.calibration_date
    if calibration.next_calibration_date:
        equipment.next_calibration_date = calibration.next_calibration_date
    else:
        equipment.next_calibration_date = calibration.calibration_date + timedelta(days=equipment.calibration_frequency_days)
    
    # Update equipment status based on calibration status
    if calibration.status == "passed":
        if equipment.status == "calibration_due":
            equipment.status = "operational"
    elif calibration.status == "failed":
        equipment.status = "out_of_service"
    
    db.add(db_calibration)
    db.commit()
    db.refresh(db_calibration)
    return db_calibration

@router.put("/{calibration_id}", response_model=CalibrationSchema)
def update_calibration(
    calibration_id: int,
    calibration_update: CalibrationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_calibration = db.query(Calibration).filter(Calibration.id == calibration_id).first()
    if not db_calibration:
        raise HTTPException(status_code=404, detail="Calibration not found")
    
    update_data = calibration_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_calibration, key, value)
    
    # Update equipment dates if changed
    if "calibration_date" in update_data or "next_calibration_date" in update_data:
        equipment = db.query(Equipment).filter(Equipment.id == db_calibration.equipment_id).first()
        if "calibration_date" in update_data:
            equipment.last_calibration_date = db_calibration.calibration_date
        if "next_calibration_date" in update_data and db_calibration.next_calibration_date:
            equipment.next_calibration_date = db_calibration.next_calibration_date
    
    db.commit()
    db.refresh(db_calibration)
    return db_calibration

@router.delete("/{calibration_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_calibration(
    calibration_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_calibration = db.query(Calibration).filter(Calibration.id == calibration_id).first()
    if not db_calibration:
        raise HTTPException(status_code=404, detail="Calibration not found")
    
    db.delete(db_calibration)
    db.commit()
    return None

@router.get("/equipment/{equipment_id}/history", response_model=List[CalibrationSchema])
def get_equipment_calibration_history(
    equipment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    calibrations = db.query(Calibration).filter(
        Calibration.equipment_id == equipment_id
    ).order_by(Calibration.calibration_date.desc()).all()
    return calibrations
