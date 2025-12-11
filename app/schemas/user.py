from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict
from typing import List, Optional
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    firstName: str = Field(..., min_length=1, max_length=50)
    lastName: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=8)
    role: str


class RoleResponse(BaseModel):
    name: str
    description: Optional[str] = None
    model_config = ConfigDict(from_attributes = True)

class RoleUserResponse(BaseModel):
    assigned_at: datetime
    role: RoleResponse
    model_config = ConfigDict(from_attributes = True)

class UserResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    is_active: bool
    is_verified: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    roles: List[str]
    model_config = ConfigDict(from_attributes = True)
    model_config = ConfigDict(populate_by_name = True)


class UserInfoResponse(BaseModel):
    user: UserResponse
    model_config = ConfigDict(from_attributes = True)
