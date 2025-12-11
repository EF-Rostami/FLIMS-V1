from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date, timedelta
from app.database import get_db
from app.models import Equipment, User
from app.schemas import EquipmentCreate, Equipment as EquipmentSchema, EquipmentUpdate
from app.dependencies import get_current_active_user

router = APIRouter(prefix="/api/equipment", tags=["Equipment"])

@router.get("/", response_model=List[EquipmentSchema])
def get_all_equipment(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    category: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(Equipment).filter(Equipment.is_active == True)
    
    if status_filter:
        query = query.filter(Equipment.status == status_filter)
    if category:
        query = query.filter(Equipment.category == category)
    
    equipment = query.offset(skip).limit(limit).all()
    return equipment

@router.get("/{equipment_id}", response_model=EquipmentSchema)
def get_equipment(
    equipment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return equipment

@router.post("/", response_model=EquipmentSchema, status_code=status.HTTP_201_CREATED)
def create_equipment(
    equipment: EquipmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Check if equipment_id already exists
    existing = db.query(Equipment).filter(Equipment.equipment_id == equipment.equipment_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Equipment ID already exists")
    
    # Calculate next due dates
    today = date.today()
    
    db_equipment = Equipment(
        **equipment.model_dump(),
        created_by=current_user.id,
        next_calibration_date=today + timedelta(days=equipment.calibration_frequency_days),
        next_maintenance_date=today + timedelta(days=equipment.maintenance_frequency_days),
        next_intermediate_check_date=today + timedelta(days=equipment.intermediate_check_frequency_days)
    )
    
    db.add(db_equipment)
    db.commit()
    db.refresh(db_equipment)
    return db_equipment

@router.put("/{equipment_id}", response_model=EquipmentSchema)
def update_equipment(
    equipment_id: int,
    equipment_update: EquipmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not db_equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    update_data = equipment_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_equipment, key, value)
    
    db.commit()
    db.refresh(db_equipment)
    return db_equipment

@router.delete("/{equipment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_equipment(
    equipment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not db_equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    # Soft delete
    db_equipment.is_active = False
    db.commit()
    return None

@router.get("/by-code/{equipment_code}", response_model=EquipmentSchema)
def get_equipment_by_code(
    equipment_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    equipment = db.query(Equipment).filter(Equipment.equipment_id == equipment_code).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return equipment
