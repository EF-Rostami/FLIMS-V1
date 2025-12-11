from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional

# Assuming RoleType is imported from app.models or app.types

# --- Department Schemas ---
class DepartmentBase(BaseModel):
    name: str

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentResponse(DepartmentBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- Position Schemas ---
class PositionBase(BaseModel):
    title: str
    description: Optional[str] = None
    department_id: int
    # Crucial field: can be null for the root position (Lab Director)
    reports_to_position_id: Optional[int] = None 

class PositionCreate(PositionBase):
    pass

class PositionResponse(PositionBase):
    id: int
    # Optional: If you want to nest the department name here
    # department: DepartmentResponse # Requires eager loading in API
    model_config = ConfigDict(from_attributes=True)


# --- EmployeePosition Schemas ---
class EmployeePositionCreate(BaseModel):
    user_id: int
    position_id: int
    is_primary: bool = True

class EmployeePositionResponse(EmployeePositionCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


# This structure is designed specifically for the Org Chart API output.

# 1. Base Employee Detail for nested output (Use the snake_case fix from before)
class EmployeeDetail(BaseModel):
    id: int
    first_name: str = Field(..., validation_alias='firstName') 
    last_name: str = Field(..., validation_alias='lastName')
    email: str
    roles: List[str] 
    
    model_config = ConfigDict(
        from_attributes=True, 
        populate_by_name=True
    )

# 2. Recursive Position Node (The final output structure)
class PositionNode(BaseModel):
    id: int
    title: str
    department_id: int
    reports_to_position_id: Optional[int] = None 
    
    # 💥 New field: Department name obtained via join, not just ID
    department_name: str 
    
    # List of employees holding this position
    employees: List[EmployeeDetail] = []
    
    # Recursion: List of positions that report to this one
    subordinates: List['PositionNode'] = []
    
    model_config = ConfigDict(
        from_attributes=True, 
        # Crucial for Pydantic v2 to handle recursion correctly
        revalidate_instances = 'always'
    )

# 💥 IMPORTANT: Call model_rebuild() for the forward reference
PositionNode.model_rebuild()

# The final API response will return the single root PositionNode
class OrgChartResponse(PositionNode):
    pass