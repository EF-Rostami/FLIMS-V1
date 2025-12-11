from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date, timedelta
from app.database import get_db
from app.models import Maintenance, Equipment, User
from app.schemas import MaintenanceCreate, Maintenance as MaintenanceSchema, MaintenanceUpdate
from app.dependencies import get_current_active_user

router = APIRouter(prefix="/api/maintenances", tags=["Maintenance"])

@router.get("/", response_model=List[MaintenanceSchema])
def get_all_maintenances(
    skip: int = 0,
    limit: int = 100,
    equipment_id: int = None,
    status_filter: str = None,
    maintenance_type: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(Maintenance)
    
    if equipment_id:
        query = query.filter(Maintenance.equipment_id == equipment_id)
    if status_filter:
        query = query.filter(Maintenance.status == status_filter)
    if maintenance_type:
        query = query.filter(Maintenance.maintenance_type == maintenance_type)
    
    maintenances = query.order_by(Maintenance.scheduled_date.desc()).offset(skip).limit(limit).all()
    return maintenances

@router.get("/{maintenance_id}", response_model=MaintenanceSchema)
def get_maintenance(
    maintenance_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    maintenance = db.query(Maintenance).filter(Maintenance.id == maintenance_id).first()
    if not maintenance:
        raise HTTPException(status_code=404, detail="Maintenance record not found")
    return maintenance

@router.post("/", response_model=MaintenanceSchema, status_code=status.HTTP_201_CREATED)
def create_maintenance(
    maintenance: MaintenanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Verify equipment exists
    equipment = db.query(Equipment).filter(Equipment.id == maintenance.equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    # Create maintenance record
    db_maintenance = Maintenance(
        **maintenance.model_dump(),
        performed_by=current_user.id
    )
    
    # Update equipment status if maintenance is in progress
    if maintenance.status == "in_progress":
        equipment.status = "under_maintenance"
    elif maintenance.status == "completed":
        equipment.status = "operational"
        equipment.last_maintenance_date = maintenance.scheduled_date
        if maintenance.next_maintenance_date:
            equipment.next_maintenance_date = maintenance.next_maintenance_date
        else:
            equipment.next_maintenance_date = maintenance.scheduled_date + timedelta(days=equipment.maintenance_frequency_days)
    
    db.add(db_maintenance)
    db.commit()
    db.refresh(db_maintenance)
    return db_maintenance

@router.put("/{maintenance_id}", response_model=MaintenanceSchema)
def update_maintenance(
    maintenance_id: int,
    maintenance_update: MaintenanceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_maintenance = db.query(Maintenance).filter(Maintenance.id == maintenance_id).first()
    if not db_maintenance:
        raise HTTPException(status_code=404, detail="Maintenance record not found")
    
    update_data = maintenance_update.model_dump(exclude_unset=True)
    
    # Update equipment status based on maintenance status changes
    if "status" in update_data:
        equipment = db.query(Equipment).filter(Equipment.id == db_maintenance.equipment_id).first()
        if update_data["status"] == "in_progress":
            equipment.status = "under_maintenance"
        elif update_data["status"] == "completed":
            equipment.status = "operational"
            if db_maintenance.scheduled_date:
                equipment.last_maintenance_date = db_maintenance.scheduled_date
            if "next_maintenance_date" in update_data and update_data["next_maintenance_date"]:
                equipment.next_maintenance_date = update_data["next_maintenance_date"]
    
    for key, value in update_data.items():
        setattr(db_maintenance, key, value)
    
    db.commit()
    db.refresh(db_maintenance)
    return db_maintenance

@router.delete("/{maintenance_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_maintenance(
    maintenance_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    db_maintenance = db.query(Maintenance).filter(Maintenance.id == maintenance_id).first()
    if not db_maintenance:
        raise HTTPException(status_code=404, detail="Maintenance record not found")
    
    db.delete(db_maintenance)
    db.commit()
    return None

@router.get("/equipment/{equipment_id}/history", response_model=List[MaintenanceSchema])
def get_equipment_maintenance_history(
    equipment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    maintenances = db.query(Maintenance).filter(
        Maintenance.equipment_id == equipment_id
    ).order_by(Maintenance.scheduled_date.desc()).all()
    return maintenances
