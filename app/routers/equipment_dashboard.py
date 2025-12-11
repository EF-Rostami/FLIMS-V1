from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List
from datetime import date, timedelta
from app.database import get_db
from app.models import Equipment, User
from app.schemas import EquipmentStats, UpcomingActivity
from app.dependencies import get_current_active_user
from app.models.equipment import EquipmentStatus

router = APIRouter(prefix="/api/equipment_dashboard", tags=["Equipment_Dashboard"])

@router.get("/stats", response_model=EquipmentStats)
def get_equipment_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    total = db.query(func.count(Equipment.id)).filter(Equipment.is_active == True).scalar()
    
    operational = db.query(func.count(Equipment.id)).filter(
        Equipment.is_active == True,
        Equipment.status == EquipmentStatus.OPERATIONAL
    ).scalar()
    
    under_maintenance = db.query(func.count(Equipment.id)).filter(
        Equipment.is_active == True,
        Equipment.status == EquipmentStatus.UNDER_MAINTENANCE
    ).scalar()
    
    calibration_due = db.query(func.count(Equipment.id)).filter(
        Equipment.is_active == True,
        Equipment.status == EquipmentStatus.CALIBRATION_DUE
    ).scalar()
    
    out_of_service = db.query(func.count(Equipment.id)).filter(
        Equipment.is_active == True,
        Equipment.status == EquipmentStatus.OUT_OF_SERVICE
    ).scalar()
    
    return {
        "total_equipment": total,
        "operational": operational,
        "under_maintenance": under_maintenance,
        "calibration_due": calibration_due,
        "out_of_service": out_of_service
    }

@router.get("/upcoming-activities", response_model=List[UpcomingActivity])
def get_upcoming_activities(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    today = date.today()
    future_date = today + timedelta(days=days)
    
    activities = []
    
    # Get upcoming calibrations
    equipment_list = db.query(Equipment).filter(
        Equipment.is_active == True,
        Equipment.next_calibration_date.isnot(None),
        Equipment.next_calibration_date <= future_date,
        Equipment.next_calibration_date >= today
    ).all()
    
    for equipment in equipment_list:
        days_until = (equipment.next_calibration_date - today).days
        activities.append({
            "equipment_id": equipment.equipment_id,
            "equipment_name": equipment.name,
            "activity_type": "calibration",
            "due_date": equipment.next_calibration_date,
            "days_until_due": days_until
        })
    
    # Get upcoming maintenance
    equipment_list = db.query(Equipment).filter(
        Equipment.is_active == True,
        Equipment.next_maintenance_date.isnot(None),
        Equipment.next_maintenance_date <= future_date,
        Equipment.next_maintenance_date >= today
    ).all()
    
    for equipment in equipment_list:
        days_until = (equipment.next_maintenance_date - today).days
        activities.append({
            "equipment_id": equipment.equipment_id,
            "equipment_name": equipment.name,
            "activity_type": "maintenance",
            "due_date": equipment.next_maintenance_date,
            "days_until_due": days_until
        })
    
    # Get upcoming intermediate checks
    equipment_list = db.query(Equipment).filter(
        Equipment.is_active == True,
        Equipment.next_intermediate_check_date.isnot(None),
        Equipment.next_intermediate_check_date <= future_date,
        Equipment.next_intermediate_check_date >= today
    ).all()
    
    for equipment in equipment_list:
        days_until = (equipment.next_intermediate_check_date - today).days
        activities.append({
            "equipment_id": equipment.equipment_id,
            "equipment_name": equipment.name,
            "activity_type": "intermediate_check",
            "due_date": equipment.next_intermediate_check_date,
            "days_until_due": days_until
        })
    
    # Sort by due date
    activities.sort(key=lambda x: x["days_until_due"])
    
    return activities

@router.get("/overdue-activities", response_model=List[UpcomingActivity])
def get_overdue_activities(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    today = date.today()
    activities = []
    
    # Get overdue calibrations
    equipment_list = db.query(Equipment).filter(
        Equipment.is_active == True,
        Equipment.next_calibration_date.isnot(None),
        Equipment.next_calibration_date < today
    ).all()
    
    for equipment in equipment_list:
        days_overdue = (today - equipment.next_calibration_date).days
        activities.append({
            "equipment_id": equipment.equipment_id,
            "equipment_name": equipment.name,
            "activity_type": "calibration",
            "due_date": equipment.next_calibration_date,
            "days_until_due": -days_overdue
        })
    
    # Get overdue maintenance
    equipment_list = db.query(Equipment).filter(
        Equipment.is_active == True,
        Equipment.next_maintenance_date.isnot(None),
        Equipment.next_maintenance_date < today
    ).all()
    
    for equipment in equipment_list:
        days_overdue = (today - equipment.next_maintenance_date).days
        activities.append({
            "equipment_id": equipment.equipment_id,
            "equipment_name": equipment.name,
            "activity_type": "maintenance",
            "due_date": equipment.next_maintenance_date,
            "days_until_due": -days_overdue
        })
    
    # Get overdue intermediate checks
    equipment_list = db.query(Equipment).filter(
        Equipment.is_active == True,
        Equipment.next_intermediate_check_date.isnot(None),
        Equipment.next_intermediate_check_date < today
    ).all()
    
    for equipment in equipment_list:
        days_overdue = (today - equipment.next_intermediate_check_date).days
        activities.append({
            "equipment_id": equipment.equipment_id,
            "equipment_name": equipment.name,
            "activity_type": "intermediate_check",
            "due_date": equipment.next_intermediate_check_date,
            "days_until_due": -days_overdue
        })
    
    # Sort by most overdue first
    activities.sort(key=lambda x: x["days_until_due"])
    
    return activities
