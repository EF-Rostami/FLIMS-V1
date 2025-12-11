from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, timedelta
from app.database import get_db
from app.models import Document, User, DocumentType, DocumentStatus, RoleType, DocumentRevision
from app.schemas import DocumentResponse, DocumentCreate, DocumentUpdate, DocumentRevisionResponse, DocumentRevisionCreate
from app.dependencies import get_current_active_user, require_roles


router = APIRouter(prefix="/api/documents", tags=["Documents"])


@router.post("", response_model=DocumentResponse)
def create_document(
    document: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([
        RoleType.ADMIN, 
        RoleType.QUALITY_MANAGER,
        RoleType.TECHNICAL_MANAGER
    ]))
):
    """Create new document"""
    db_doc = db.query(Document).filter(
       Document.document_number == document.document_number
    ).first()
    if db_doc:
        raise HTTPException(status_code=400, detail="Document number already exists")
    
    db_doc = Document(
        **document.model_dump(),
        created_by_id=current_user.id
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    return db_doc

@router.get("", response_model=List[DocumentResponse])
def list_documents(
    skip: int = 0,
    limit: int = 100,
    document_type: Optional[DocumentType] = None,
    status: Optional[DocumentStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List documents with filters"""
    query = db.query(Document)
    
    if document_type:
        query = query.filter(Document.document_type == document_type)
    if status:
        query = query.filter(Document.status == status)
    
    documents = query.offset(skip).limit(limit).all()
    return documents



@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get document by ID"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@router.put("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_id: int,
    document_update: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([
        RoleType.ADMIN, 
        RoleType.QUALITY_MANAGER,
        RoleType.TECHNICAL_MANAGER
    ]))
):
    """Update document"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    for key, value in document_update.model_dump(exclude_unset=True).items():
        setattr(document, key, value)
    
    db.commit()
    db.refresh(document)
    return document


@router.post("/{document_id}/approve")
def approve_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([
        RoleType.ADMIN, 
        RoleType.QUALITY_MANAGER
    ]))
):
    """Approve document"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    document.status = DocumentStatus.APPROVED
    document.approved_by_id = current_user.id
    document.approval_date = date.today()
    document.effective_date = date.today()
    
    db.commit()
    return {"message": "Document approved successfully"}

@router.post("/{document_id}/revisions", response_model=DocumentRevisionResponse)
def create_document_revision(
    document_id: int,
    revision: DocumentRevisionCreate,
    db: Session = Depends(get_db),
    current_user:User = Depends(require_roles([
        RoleType.ADMIN, 
        RoleType.QUALITY_MANAGER,
        RoleType.TECHNICAL_MANAGER
    ]))
):
    """Create document revision"""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    db_revision = DocumentRevision(
        document_id=document_id,
        version=revision.version,
        changes_summary=revision.changes_summary,
        revised_by_id=current_user.id
    )
    db.add(db_revision)
    
    # Update document version
    document.version = revision.version
    document.status = DocumentStatus.IN_REVIEW
    
    db.commit()
    db.refresh(db_revision)
    return db_revision