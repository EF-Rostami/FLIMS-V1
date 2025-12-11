# /app/routers/employee_positions.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import User, Position, EmployeePosition
from app.schemas import EmployeePositionCreate, EmployeePositionResponse
from app.dependencies import get_current_active_user, RoleType 

router = APIRouter(prefix="/api/employee_positions", tags=["Personnel Assignment"])

# --- Helper for Authorization ---
# This remains the same: typically Admin or Quality Manager handles assignments.
def check_admin_or_manager(user: User):
    """Checks if the user has a role that can manage employee positions."""
    if not any(role.role.name in [RoleType.ADMIN.value, RoleType.QUALITY_MANAGER.value] for role in user.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to manage personnel assignments."
        )

# 0. READ All Assignments
@router.get("/all", response_model=List[EmployeePositionResponse])
def get_all_assignments(db: Session = Depends(get_db)):
    """Retrieve all employee position assignments for the list view."""
    # Note: No authorization check needed here, as the main page already requires login.
    assignments = db.query(EmployeePosition).all()
    return assignments

# 1. READ Assignments for a specific User
@router.get("/user/{user_id}", response_model=List[EmployeePositionResponse])
def get_user_positions(user_id: int, db: Session = Depends(get_db)):
    """Retrieve all position assignments for a specific user."""
    assignments = db.query(EmployeePosition).filter(EmployeePosition.user_id == user_id).all()
    return assignments

# 2. READ Employees assigned to a specific Position
@router.get("/position/{position_id}", response_model=List[EmployeePositionResponse])
def get_position_employees(position_id: int, db: Session = Depends(get_db)):
    """Retrieve all employees currently holding a specific position."""
    assignments = db.query(EmployeePosition).filter(EmployeePosition.position_id == position_id).all()
    return assignments


# 3. CREATE (Assign) a new EmployeePosition link
@router.post("/", response_model=EmployeePositionResponse, status_code=status.HTTP_201_CREATED)
def assign_position_to_employee(
    assignment: EmployeePositionCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Assigns a user to a position."""
    check_admin_or_manager(current_user)
    
    # Validation 1: Check if User and Position exist
    if not db.query(User).filter(User.id == assignment.user_id).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User not found.")
    if not db.query(Position).filter(Position.id == assignment.position_id).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Position not found.")

    # Validation 2: Check for duplicate assignment
    existing_link = db.query(EmployeePosition).filter(
        EmployeePosition.user_id == assignment.user_id,
        EmployeePosition.position_id == assignment.position_id
    ).first()
    if existing_link:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is already assigned to this position.")
        
    # Validation 3 (Primary Role Logic): If the new assignment is set as primary, 
    # all existing primary assignments for this user must be set to non-primary (is_primary=False).
    if assignment.is_primary:
        db.query(EmployeePosition).filter(
            EmployeePosition.user_id == assignment.user_id,
            EmployeePosition.is_primary == True
        ).update({"is_primary": False})

    db_link = EmployeePosition(**assignment.model_dump())
    db.add(db_link)
    db.commit()
    db.refresh(db_link)
    return db_link

# 4. UPDATE an EmployeePosition link (mostly to change `is_primary`)
@router.put("/{link_id}", response_model=EmployeePositionResponse)
def update_employee_position(
    link_id: int, 
    assignment: EmployeePositionCreate, # Reuse the create schema for the body, but ID is from the URL
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Updates an existing assignment link (e.g., changes primary status)."""
    check_admin_or_manager(current_user)
    
    db_link = db.query(EmployeePosition).filter(EmployeePosition.id == link_id).first()
    if db_link is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment link not found.")

    # Validation 1 (Primary Role Logic): If the new assignment is set as primary, 
    # all other existing primary assignments for this user must be set to non-primary.
    if assignment.is_primary:
        db.query(EmployeePosition).filter(
            EmployeePosition.user_id == db_link.user_id,
            EmployeePosition.is_primary == True,
            EmployeePosition.id != link_id # Don't update the current link yet
        ).update({"is_primary": False})
        
    # Apply updates. NOTE: We typically only update `is_primary` here, not the user_id or position_id
    # as that would effectively be deleting and recreating the link.
    db_link.is_primary = assignment.is_primary 
    
    db.commit()
    db.refresh(db_link)
    return db_link

# 5. DELETE (Remove) an EmployeePosition link
@router.delete("/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_position_from_employee(
    link_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Removes a position assignment link."""
    check_admin_or_manager(current_user)
        
    db_link = db.query(EmployeePosition).filter(EmployeePosition.id == link_id).first()
    
    if db_link is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment link not found.")
        
    db.delete(db_link)
    db.commit()
    return {"ok": True}