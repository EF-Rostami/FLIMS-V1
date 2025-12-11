# /app/routers/departments.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Department, User
from app.schemas import DepartmentCreate, DepartmentResponse
from app.dependencies import get_current_active_user, RoleType # Assuming RoleType is defined

router = APIRouter(prefix="/api/departments", tags=["Departments"])

# --- Helper for Authorization ---
def check_admin_or_manager(user: User):
    """Checks if the user has a role that can manage departments."""
    # Assuming user.roles is a relationship that gives you access to role names/types
    if not any(role.role.name in [RoleType.ADMIN.value, RoleType.QUALITY_MANAGER.value] for role in user.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to manage departments."
        )


# 1. READ all Departments
@router.get("/", response_model=List[DepartmentResponse])
def read_departments(db: Session = Depends(get_db)):
    """Retrieve all departments."""
    departments = db.query(Department).all()
    return departments

# 2. CREATE a new Department
@router.post("/", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
def create_department(
    dept: DepartmentCreate, 
    db: Session = Depends(get_db),
    # Only Admin or Quality Manager can create departments
    current_user: User = Depends(get_current_active_user)
):
    """Create a new department."""
    # Check authorization
    check_admin_or_manager(current_user)
    
    # Check if department already exists
    if db.query(Department).filter(Department.name == dept.name).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department name already exists.")
        
    db_dept = Department(name=dept.name)
    db.add(db_dept)
    db.commit()
    db.refresh(db_dept)
    return db_dept

# 3. UPDATE a Department
@router.put("/{department_id}", response_model=DepartmentResponse)
def update_department(
    department_id: int, 
    dept: DepartmentCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update an existing department."""
    check_admin_or_manager(current_user)
    
    db_dept = db.query(Department).filter(Department.id == department_id).first()
    
    if db_dept is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found.")
        
    db_dept.name = dept.name
    db.commit()
    db.refresh(db_dept)
    return db_dept

# 4. DELETE a Department (Be careful with cascade deletes!)
@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_department(
    department_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a department."""
    # Note: Only Admin should typically perform deletes.
    if not any(role.role.name == RoleType.ADMIN.value for role in current_user.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators are authorized to delete departments."
        )
        
    db_dept = db.query(Department).filter(Department.id == department_id).first()
    
    if db_dept is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found.")
        
    # CRITICAL CHECK: Prevent deleting departments that still have positions linked
    if db.query(Department).join(Department.positions).filter(Department.id == department_id).first():
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete department. It still has active positions linked."
        )
        
    db.delete(db_dept)
    db.commit()
    return {"ok": True}