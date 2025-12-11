# /app/routers/positions.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Position, Department, User
from app.schemas import PositionCreate, PositionResponse # Assuming PositionResponse has DepartmentBase nested or similar
from app.dependencies import get_current_active_user, RoleType 

router = APIRouter(prefix="/api/positions", tags=["Positions"])

# --- Helper for Authorization (same as departments) ---
def check_admin_or_manager(user: User):
    """Checks if the user has a role that can manage positions."""
    # Assuming user.roles is a relationship that gives you access to role names/types
    if not any(role.role.name in [RoleType.ADMIN.value, RoleType.QUALITY_MANAGER.value] for role in user.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to manage positions."
        )

# 1. READ all Positions (List)
@router.get("/", response_model=List[PositionResponse])
def read_positions(db: Session = Depends(get_db)):
    """Retrieve all positions."""
    # Note: To return PositionResponse, you must ensure it can handle the department_id foreign key.
    # In a real app, you might use joinedload to include department details here.
    positions = db.query(Position).all()
    return positions

# 2. READ a single Position
@router.get("/{position_id}", response_model=PositionResponse)
def read_position(position_id: int, db: Session = Depends(get_db)):
    """Retrieve a single position by ID."""
    position = db.query(Position).filter(Position.id == position_id).first()
    if position is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Position not found.")
    return position

# 3. CREATE a new Position
@router.post("/", response_model=PositionResponse, status_code=status.HTTP_201_CREATED)
def create_position(
    pos: PositionCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new position, ensuring the department and reporting line exist.
    """
    check_admin_or_manager(current_user)
    
    # Validation 1: Check if department exists
    if not db.query(Department).filter(Department.id == pos.department_id).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Department does not exist.")
    
    # Validation 2: Check if reports_to_position exists (if provided)
    if pos.reports_to_position_id is not None:
        if not db.query(Position).filter(Position.id == pos.reports_to_position_id).first():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reports-to Position ID is invalid.")
            
    # Validation 3: Prevent self-reporting (a position cannot report to itself, though SQLAlchemy handles this via FK)
    # This check is more critical for UPDATE but good practice here too.
    # if pos.reports_to_position_id == pos.id:
    #     raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A position cannot report to itself.")
        
    db_pos = Position(
        title=pos.title,
        description=pos.description,
        department_id=pos.department_id,
        reports_to_position_id=pos.reports_to_position_id
    )
    db.add(db_pos)
    db.commit()
    db.refresh(db_pos)
    return db_pos

# 4. UPDATE an existing Position
@router.put("/{position_id}", response_model=PositionResponse)
def update_position(
    position_id: int, 
    pos: PositionCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update an existing position, including changing its reporting structure."""
    check_admin_or_manager(current_user)
    
    db_pos = db.query(Position).filter(Position.id == position_id).first()
    
    if db_pos is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Position not found.")
        
    # Prevent the position from reporting to itself (Crucial check)
    if pos.reports_to_position_id == position_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A position cannot report to itself.")
        
    # Validation 2: Check if new reports_to_position exists (if provided)
    if pos.reports_to_position_id is not None:
        if not db.query(Position).filter(Position.id == pos.reports_to_position_id).first():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reports-to Position ID is invalid.")
            
    # Apply updates
    db_pos.title = pos.title
    db_pos.description = pos.description
    db_pos.department_id = pos.department_id
    db_pos.reports_to_position_id = pos.reports_to_position_id
    
    # NOTE: You may want to add logic here to prevent cyclical reporting structures (A reports to B, B reports to A).
    
    db.commit()
    db.refresh(db_pos)
    return db_pos

# 5. DELETE a Position
@router.delete("/{position_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_position(
    position_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a position. Requires complex checks."""
    if not any(role.role.name == RoleType.ADMIN.value for role in current_user.roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators are authorized to delete positions."
        )
        
    db_pos = db.query(Position).filter(Position.id == position_id).first()
    
    if db_pos is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Position not found.")
        
    # CRITICAL CHECK 1: Prevent deletion if employees are currently holding this position
    if db.query(Position).join(Position.employee_links).filter(Position.id == position_id).first():
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete position. Employees are currently assigned to this role."
        )

    # CRITICAL CHECK 2: Prevent deletion if other positions report to this one
    if db.query(Position).filter(Position.reports_to_position_id == position_id).first():
         raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete position. Other positions report to this one. Re-assign subordinates first."
        )

    db.delete(db_pos)
    db.commit()
    return {"ok": True}