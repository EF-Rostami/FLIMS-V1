from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, timedelta
from app.database import get_db
from app.models import User, RoleType, NonConformity, NonConformityStatus
from app.schemas import NonConformityResponse, NonConformityCreate, NonConformityUpdate
from app.dependencies import get_current_active_user, require_roles


router = APIRouter(prefix="/api/non-conformities", tags=["Non-conformities"])


@router.post("", response_model=NonConformityResponse)
def create_non_conformity(
    nc: NonConformityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create new non-conformity"""
    db_nc = NonConformity(**nc.model_dump())
    db.add(db_nc)
    db.commit()
    db.refresh(db_nc)
    return db_nc

@router.get("", response_model=List[NonConformityResponse])
def list_non_conformities(
    skip: int = 0,
    limit: int = 100,
    status: Optional[NonConformityStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List non-conformities"""
    query = db.query(NonConformity)
    if status:
        query = query.filter(NonConformity.status == status)
    return query.offset(skip).limit(limit).all()

@router.get("/{nc_id}", response_model=NonConformityResponse)
def get_non_conformity(
    nc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get audit by ID"""
    audit = db.query(NonConformity).filter(NonConformity.id == nc_id).first()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    return audit

@router.put("/{nc_id}", response_model=NonConformityResponse)
def update_non_conformity(
    nc_id: int,
    nc_update: NonConformityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update non-conformity"""
    nc = db.query(NonConformity).filter(NonConformity.id == nc_id).first()
    if not nc:
        raise HTTPException(status_code=404, detail="Not found")
    for key, value in nc_update.model_dump(exclude_unset=True).items():
        setattr(nc, key, value)
    db.commit()
    db.refresh(nc)
    return nc