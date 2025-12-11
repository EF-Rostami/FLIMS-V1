# /app/routers/orgchart.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Dict, Any, Optional

# Assuming your imports are structured correctly
from app.database import get_db
from app.models import (
    User, Department, Position, EmployeePosition, 
    RoleUser, Role  # Need RoleUser and Role for the nested roles
)
from app.schemas import OrgChartResponse, EmployeeDetail, PositionNode, ConfigDict
from app.dependencies import get_current_active_user # Assuming you want authentication


router = APIRouter(prefix="/api/orgchart", tags=["Organization Chart"])

# --- Helper Function for Tree Construction ---

def build_org_chart_tree(raw_positions_data: List[Position]) -> Optional[PositionNode]:
    """
    Constructs a recursive tree structure (PositionNode) from a flat list 
    of Position objects, including nested employees and departments.
    """
    
    # 1. Map all positions by ID for quick lookup and initialization
    position_map: Dict[int, PositionNode] = {}
    
    # Initialize position nodes and gather employee data
    for pos_obj in raw_positions_data:
        
        # Prepare employee details for the current position
        employees_at_pos: List[EmployeeDetail] = []
        for emp_link in pos_obj.employee_links:
            user = emp_link.user
            
            # Extract roles (list of role names)
            role_names = [ru.role.name for ru in user.roles] 
            
            # Map SQLAlchemy User attributes to Pydantic EmployeeDetail fields
            employee_data = {
                'id': user.id,
                'firstName': user.firstName,  # Use original column names for validation_alias
                'lastName': user.lastName,
                'email': user.email,
                'roles': role_names
            }
            employees_at_pos.append(EmployeeDetail.model_validate(employee_data))

        # Create the PositionNode instance
        position_node = PositionNode(
            id=pos_obj.id,
            title=pos_obj.title,
            department_id=pos_obj.department_id,
            reports_to_position_id=pos_obj.reports_to_position_id,
            department_name=pos_obj.department.name, # Access the eagerly loaded Department
            employees=employees_at_pos,
            subordinates=[]
        )
        position_map[pos_obj.id] = position_node

    root_node: Optional[PositionNode] = None
    
    # 2. Assign subordinates (children) to their managers (parents)
    for pos_id, current_node in position_map.items():
        manager_id = current_node.reports_to_position_id
        
        if manager_id is not None and manager_id in position_map:
            # This node reports to another position, add it as a subordinate
            manager_node = position_map[manager_id]
            manager_node.subordinates.append(current_node)
            
        elif manager_id is None:
            # If reports_to_position_id is None, this is the root position (e.g., Lab Director)
            if root_node:
                # Handle case where multiple positions report to nobody (error state)
                print(f"Warning: Found multiple root positions: {root_node.title} and {current_node.title}")
            root_node = current_node
            
    return root_node


# --- API Endpoint ---

@router.get("", response_model=OrgChartResponse)
def get_organization_chart(db: Session = Depends(get_db), 
                           # Example: require any authenticated user to view the chart
                           current_user: User = Depends(get_current_active_user)): 
    """
    Fetches the full organizational chart tree structure, starting from the root position.
    """
    
    # 1. Eagerly Load all necessary relationships in a single query:
    # Position -> Department
    # Position -> EmployeePosition -> User
    # EmployeePosition -> User -> RoleUser -> Role
    positions = db.query(Position).options(
        joinedload(Position.department), # For department_name
        joinedload(Position.employee_links).joinedload(EmployeePosition.user).joinedload(User.roles).joinedload(RoleUser.role) # For nested employees and their roles
    ).all()
    
    if not positions:
        raise HTTPException(status_code=404, detail="No positions defined to build chart.")
        
    # 2. Build the recursive tree structure
    org_chart = build_org_chart_tree(positions)
    
    if not org_chart:
        raise HTTPException(status_code=400, detail="Organization hierarchy root not found. Ensure one Position has reports_to_position_id NULL.")
        
    return org_chart