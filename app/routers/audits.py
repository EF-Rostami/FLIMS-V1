from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload  # <-- Added joinedload
from typing import List, Optional
from app.database import get_db
from app.models import User, RoleType, Audit, AuditType, AuditFinding # Ensure models are imported
from app.schemas import AuditResponse, AuditCreate, AuditUpdate, AuditFindingCreate, AuditFindingResponse # Ensure schemas are imported
from app.dependencies import get_current_active_user, require_roles


router = APIRouter(prefix="/api/audits", tags=["Audits"])


@router.post("", response_model=AuditResponse)
def create_audit(
    audit: AuditCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([
        RoleType.ADMIN,
        RoleType.QUALITY_MANAGER,
        RoleType.AUDITOR
    ]))
):
    """Create new audit, assigning the current user as the lead auditor."""
    db_audit = Audit(
        **audit.model_dump(),
        # Automatically set the lead auditor to the user creating the audit
        lead_auditor_id=current_user.id 
    )
    db.add(db_audit)
    db.commit()
    db.refresh(db_audit)
    return db_audit

@router.get("", response_model=List[AuditResponse])
def list_audits(
    skip: int = 0,
    limit: int = 100,
    audit_type: Optional[AuditType] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    List audits.
    Includes eager loading of the lead_auditor to prevent N+1 queries.
    """
    # 💥 FIX: Eagerly load the lead_auditor relationship
    query = db.query(Audit).options(
        joinedload(Audit.lead_auditor)
    )
    
    if audit_type:
        query = query.filter(Audit.audit_type == audit_type)
    
    audits = query.offset(skip).limit(limit).all()
    return audits

@router.get("/{audit_id}", response_model=AuditResponse)
def get_audit(
    audit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get audit by ID.
    Includes eager loading of the lead_auditor for display efficiency.
    """
    # 💥 FIX: Eagerly load the lead_auditor relationship
    audit = db.query(Audit).options(
        joinedload(Audit.lead_auditor)
    ).filter(Audit.id == audit_id).first()
    
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    return audit

@router.put("/{audit_id}", response_model=AuditResponse)
def update_audit(
    audit_id: int,
    audit_update: AuditUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([
        RoleType.ADMIN,
        RoleType.QUALITY_MANAGER,
        RoleType.AUDITOR
    ]))
):
    """Update audit details."""
    # Note: Using get_audit logic here without eager loading is fine, 
    # as we only need the object to update it, not for complex serialization logic.
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    # Iterate over the updated fields and set attributes
    for key, value in audit_update.model_dump(exclude_unset=True).items():
        setattr(audit, key, value)
    
    db.commit()
    db.refresh(audit)
    return audit

@router.post("/{audit_id}/findings", response_model=AuditFindingResponse)
def create_audit_finding(
    audit_id: int,
    finding: AuditFindingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([
        RoleType.ADMIN,
        RoleType.QUALITY_MANAGER,
        RoleType.AUDITOR
    ]))
):
    """Add a new finding to a specific audit."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    
    db_finding = AuditFinding(
        audit_id=audit_id,
        **finding.model_dump()
    )
    db.add(db_finding)
    db.commit()
    db.refresh(db_finding)
    return db_finding

@router.get("/{audit_id}/findings", response_model=List[AuditFindingResponse])
def list_audit_findings(
    audit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all findings associated with a specific audit ID."""
    findings = db.query(AuditFinding).filter(
        AuditFinding.audit_id == audit_id
    ).all()
    return findings