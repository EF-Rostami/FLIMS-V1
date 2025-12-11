
import os
from typing import List
from fastapi import  Depends, HTTPException, Query, status, Request, Path, APIRouter, Response
import secrets
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session, joinedload
from jose import JWTError, jwt
from datetime import datetime, timezone, timedelta
import uuid


from app.database import get_db
from app.models import User, RoleUser
from app.schemas import UserResponse

from app.dependencies import get_current_user, get_admin_user

router = APIRouter(prefix="/api/users", tags=["USERS"])


@router.get("", response_model=List[UserResponse])
def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    category: str = Query(None),
    is_mandatory: bool = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """Retrieves a list of users, using manual Pydantic mapping for safety."""
    
    # 💥 Eager Loading: Ensure roles are loaded for every user in the list
    query = db.query(User).options(
        joinedload(User.roles).joinedload(RoleUser.role)
    )
    
    if category:
        # NOTE: Filter logic may need adjustment for manual schema construction
        pass 
    
    if is_mandatory is not None:
        pass 

    users = query.offset(skip).limit(limit).all()
    
    # 💥 Manual List Construction
    response_list: List[UserResponse] = []
    
    for user in users:
        # Extract role names
        role_names = [role_user.role.name for role_user in user.roles]
        
        # Manually construct Pydantic object
        user_data = UserResponse(
            id=user.id,
            email=user.email,
            first_name=user.firstName, 
            last_name=user.lastName,
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
            updated_at=user.updated_at,
            roles=role_names
        )
        response_list.append(user_data)
        
    return response_list

@router.get("/{id}", response_model=UserResponse)
def get_user(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieves a single user by ID using manual Pydantic mapping."""
    
    # Eagerly load roles to prevent database errors during role_names iteration
    user = db.query(User).options(
        joinedload(User.roles).joinedload(RoleUser.role)
    ).filter(User.id == id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
        
    # Manual role name extraction
    role_names = [role_user.role.name for role_user in user.roles]
    
    # 💥 Manual Pydantic Mapping (Mapping camelCase columns to snake_case schema fields)
    user_data = UserResponse(
        id=user.id,
        email=user.email,
        first_name=user.firstName,   # Map firstName column to first_name field
        last_name=user.lastName,     # Map lastName column to last_name field
        is_active=user.is_active,
        is_verified=user.is_verified,
        created_at=user.created_at,
        updated_at=user.updated_at,
        roles=role_names             # Map List[str] to roles field
    )
    
    return user_data