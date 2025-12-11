import pytest
from datetime import date, timedelta
from app.models import Document, User, DocumentType, DocumentStatus, RoleType, DocumentRevision, Role, RoleUser
from app.utils.security import get_password_hash
import jwt
import uuid
from datetime import datetime, timezone
from app.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

"""
NOTE: There's a bug in documents.py - the revision route has duplicate /api/documents:
@router.post("/api/documents/{document_id}/revisions", ...)

Since router prefix is already "/api/documents", it should be:
@router.post("/{document_id}/revisions", ...)

Fix this in documents.py by changing line:
@router.post("/api/documents/{document_id}/revisions", response_model=DocumentRevisionResponse)
to:
@router.post("/{document_id}/revisions", response_model=DocumentRevisionResponse)
"""


@pytest.fixture
def sample_document_data():
    """Sample document data for testing"""
    return {
        "document_number": "DOC-001",
        "title": "Test Document",
        "document_type": DocumentType.PROCEDURE,
        "version": "1.0",
        "status": DocumentStatus.DRAFT,
        "description": "This is a test document",
        "file_path": "/documents/test.pdf"
    }


@pytest.fixture
def create_admin_user(db_session):
    """Create an admin user with proper role"""
    user = User(
        email="admin@example.com",
        firstName="Admin",
        lastName="User",
        password_hash=get_password_hash("AdminPass123!"),
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    role = db_session.query(Role).filter(Role.name == RoleType.ADMIN).first()
    if not role:
        role = Role(name=RoleType.ADMIN)
        db_session.add(role)
        db_session.commit()
        db_session.refresh(role)
    
    role_user = RoleUser(user_id=user.id, role_id=role.id)
    db_session.add(role_user)
    db_session.commit()
    
    return user


@pytest.fixture
def create_quality_manager_user(db_session):
    """Create a quality manager user with proper role"""
    user = User(
        email="qm@example.com",
        firstName="Quality",
        lastName="Manager",
        password_hash=get_password_hash("QMPass123!"),
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    role = db_session.query(Role).filter(Role.name == RoleType.QUALITY_MANAGER).first()
    if not role:
        role = Role(name=RoleType.QUALITY_MANAGER)
        db_session.add(role)
        db_session.commit()
        db_session.refresh(role)
    
    role_user = RoleUser(user_id=user.id, role_id=role.id)
    db_session.add(role_user)
    db_session.commit()
    
    return user


@pytest.fixture
def create_technical_manager_user(db_session):
    """Create a technical manager user with proper role"""
    user = User(
        email="tm@example.com",
        firstName="Technical",
        lastName="Manager",
        password_hash=get_password_hash("TMPass123!"),
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    role = db_session.query(Role).filter(Role.name == RoleType.TECHNICAL_MANAGER).first()
    if not role:
        role = Role(name=RoleType.TECHNICAL_MANAGER)
        db_session.add(role)
        db_session.commit()
        db_session.refresh(role)
    
    role_user = RoleUser(user_id=user.id, role_id=role.id)
    db_session.add(role_user)
    db_session.commit()
    
    return user


@pytest.fixture
def create_regular_user(db_session):
    """Create a regular user without special roles"""
    user = User(
        email="user@example.com",
        firstName="Regular",
        lastName="User",
        password_hash=get_password_hash("UserPass123!"),
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    return user


@pytest.fixture
def admin_auth_headers(create_admin_user, client):
    """Create authentication headers for admin user"""
    # Login to get a real token
    login_response = client.post("/auth/login", json={
        "email": "admin@example.com",
        "password": "AdminPass123!"
    })
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def quality_manager_auth_headers(create_quality_manager_user, client):
    """Create authentication headers for quality manager user"""
    login_response = client.post("/auth/login", json={
        "email": "qm@example.com",
        "password": "QMPass123!"
    })
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def technical_manager_auth_headers(create_technical_manager_user, client):
    """Create authentication headers for technical manager user"""
    login_response = client.post("/auth/login", json={
        "email": "tm@example.com",
        "password": "TMPass123!"
    })
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def regular_user_auth_headers(create_regular_user, client):
    """Create authentication headers for regular user"""
    login_response = client.post("/auth/login", json={
        "email": "user@example.com",
        "password": "UserPass123!"
    })
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def create_test_document(db_session, create_admin_user, sample_document_data):
    """Create a test document in the database"""
    document = Document(
        **sample_document_data,
        created_by_id=create_admin_user.id
    )
    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)
    return document


class TestCreateDocumentEndpoint:
    """Tests for POST /api/documents endpoint"""
    
    def test_create_document_as_admin(self, client, sample_document_data, admin_auth_headers):
        """Test successful document creation as admin"""
        response = client.post(
            "/api/documents",
            json=sample_document_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["document_number"] == sample_document_data["document_number"]
        assert data["title"] == sample_document_data["title"]
        assert data["document_type"] == sample_document_data["document_type"]
        assert "id" in data
        assert "created_by_id" in data
    
    def test_create_document_as_quality_manager(self, client, sample_document_data, quality_manager_auth_headers):
        """Test successful document creation as quality manager"""
        response = client.post(
            "/api/documents",
            json=sample_document_data,
            headers=quality_manager_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["document_number"] == sample_document_data["document_number"]
    
    def test_create_document_as_technical_manager(self, client, sample_document_data, technical_manager_auth_headers):
        """Test successful document creation as technical manager"""
        response = client.post(
            "/api/documents",
            json=sample_document_data,
            headers=technical_manager_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["document_number"] == sample_document_data["document_number"]
    
    def test_create_document_as_regular_user(self, client, sample_document_data, regular_user_auth_headers):
        """Test document creation fails for regular user without proper role"""
        response = client.post(
            "/api/documents",
            json=sample_document_data,
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 403
    
    def test_create_document_duplicate_number(self, client, sample_document_data, admin_auth_headers, create_test_document):
        """Test document creation fails with duplicate document number"""
        response = client.post(
            "/api/documents",
            json=sample_document_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 400
        assert response.json()["detail"] == "Document number already exists"
    
    def test_create_document_without_auth(self, client, sample_document_data):
        """Test document creation fails without authentication"""
        response = client.post("/api/documents", json=sample_document_data)
        
        assert response.status_code in [401, 403]
    
    def test_create_document_missing_fields(self, client, admin_auth_headers):
        """Test document creation with missing required fields"""
        incomplete_data = {
            "document_number": "DOC-002",
            "title": "Incomplete Document"
        }
        response = client.post(
            "/api/documents",
            json=incomplete_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 422


class TestListDocumentsEndpoint:
    """Tests for GET /api/documents endpoint"""
    
    def test_list_documents_success(self, client, regular_user_auth_headers, create_test_document):
        """Test successful document listing"""
        response = client.get("/api/documents", headers=regular_user_auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["document_number"] == create_test_document.document_number
    
    def test_list_documents_with_type_filter(self, client, regular_user_auth_headers, db_session, create_admin_user):
        """Test document listing with document type filter"""
        doc1 = Document(
            document_number="DOC-PROC-001",
            title="Procedure Document",
            document_type=DocumentType.PROCEDURE,
            version="1.0",
            status=DocumentStatus.DRAFT,
            created_by_id=create_admin_user.id
        )
        doc2 = Document(
            document_number="DOC-POLICY-001",
            title="Policy Document",
            document_type=DocumentType.POLICY,
            version="1.0",
            status=DocumentStatus.DRAFT,
            created_by_id=create_admin_user.id
        )
        db_session.add_all([doc1, doc2])
        db_session.commit()
        
        response = client.get(
            f"/api/documents?document_type={DocumentType.PROCEDURE.value}",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(doc["document_type"] == DocumentType.PROCEDURE for doc in data)
    
    def test_list_documents_with_status_filter(self, client, regular_user_auth_headers, db_session, create_admin_user):
        """Test document listing with status filter"""
        doc1 = Document(
            document_number="DOC-DRAFT-001",
            title="Draft Document",
            document_type=DocumentType.PROCEDURE,
            version="1.0",
            status=DocumentStatus.DRAFT,
            created_by_id=create_admin_user.id
        )
        doc2 = Document(
            document_number="DOC-APPROVED-001",
            title="Approved Document",
            document_type=DocumentType.PROCEDURE,
            version="1.0",
            status=DocumentStatus.APPROVED,
            created_by_id=create_admin_user.id
        )
        db_session.add_all([doc1, doc2])
        db_session.commit()
        
        response = client.get(
            f"/api/documents?status={DocumentStatus.APPROVED.value}",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(doc["status"] == DocumentStatus.APPROVED for doc in data)
    
    def test_list_documents_with_pagination(self, client, regular_user_auth_headers, db_session, create_admin_user):
        """Test document listing with pagination"""
        for i in range(5):
            doc = Document(
                document_number=f"DOC-PAGE-{i:03d}",
                title=f"Document {i}",
                document_type=DocumentType.PROCEDURE,
                version="1.0",
                status=DocumentStatus.DRAFT,
                created_by_id=create_admin_user.id
            )
            db_session.add(doc)
        db_session.commit()
        
        response = client.get(
            "/api/documents?skip=2&limit=2",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) <= 2
    
    def test_list_documents_without_auth(self, client):
        """Test document listing fails without authentication"""
        response = client.get("/api/documents")
        
        assert response.status_code in [401, 403]


class TestGetDocumentEndpoint:
    """Tests for GET /api/documents/{document_id} endpoint"""
    
    def test_get_document_success(self, client, regular_user_auth_headers, create_test_document):
        """Test successful retrieval of single document"""
        response = client.get(
            f"/api/documents/{create_test_document.id}",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == create_test_document.id
        assert data["document_number"] == create_test_document.document_number
        assert data["title"] == create_test_document.title
    
    def test_get_document_not_found(self, client, regular_user_auth_headers):
        """Test get document with non-existent ID"""
        response = client.get(
            "/api/documents/99999",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Document not found"
    
    def test_get_document_without_auth(self, client, create_test_document):
        """Test get document fails without authentication"""
        response = client.get(f"/api/documents/{create_test_document.id}")
        
        assert response.status_code in [401, 403]


class TestUpdateDocumentEndpoint:
    """Tests for PUT /api/documents/{document_id} endpoint"""
    
    def test_update_document_as_admin(self, client, admin_auth_headers, create_test_document):
        """Test successful document update as admin"""
        update_data = {
            "title": "Updated Document Title",
            "description": "Updated description"
        }
        response = client.put(
            f"/api/documents/{create_test_document.id}",
            json=update_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["description"] == update_data["description"]
        assert data["document_number"] == create_test_document.document_number
    
    def test_update_document_as_quality_manager(self, client, quality_manager_auth_headers, create_test_document):
        """Test successful document update as quality manager"""
        update_data = {"title": "QM Updated Title"}
        response = client.put(
            f"/api/documents/{create_test_document.id}",
            json=update_data,
            headers=quality_manager_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == update_data["title"]
    
    def test_update_document_as_technical_manager(self, client, technical_manager_auth_headers, create_test_document):
        """Test successful document update as technical manager"""
        update_data = {"version": "2.0"}
        response = client.put(
            f"/api/documents/{create_test_document.id}",
            json=update_data,
            headers=technical_manager_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["version"] == update_data["version"]
    
    def test_update_document_as_regular_user(self, client, regular_user_auth_headers, create_test_document):
        """Test document update fails for regular user"""
        update_data = {"title": "Unauthorized Update"}
        response = client.put(
            f"/api/documents/{create_test_document.id}",
            json=update_data,
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 403
    
    def test_update_document_not_found(self, client, admin_auth_headers):
        """Test update document with non-existent ID"""
        update_data = {"title": "Updated Title"}
        response = client.put(
            "/api/documents/99999",
            json=update_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Document not found"
    
    def test_update_document_without_auth(self, client, create_test_document):
        """Test update document fails without authentication"""
        update_data = {"title": "Updated Title"}
        response = client.put(
            f"/api/documents/{create_test_document.id}",
            json=update_data
        )
        
        assert response.status_code in [401, 403]


class TestApproveDocumentEndpoint:
    """Tests for POST /api/documents/{document_id}/approve endpoint"""
    
    def test_approve_document_as_admin(self, client, admin_auth_headers, create_test_document, db_session):
        """Test successful document approval as admin"""
        response = client.post(
            f"/api/documents/{create_test_document.id}/approve",
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        assert response.json()["message"] == "Document approved successfully"
        
        db_session.refresh(create_test_document)
        assert create_test_document.status == DocumentStatus.APPROVED
        assert create_test_document.approval_date == date.today()
        assert create_test_document.effective_date == date.today()
        assert create_test_document.approved_by_id is not None
    
    def test_approve_document_as_quality_manager(self, client, quality_manager_auth_headers, db_session, create_admin_user):
        """Test successful document approval as quality manager"""
        document = Document(
            document_number="DOC-APPROVE-QM",
            title="Document to Approve",
            document_type=DocumentType.PROCEDURE,
            version="1.0",
            status=DocumentStatus.IN_REVIEW,
            created_by_id=create_admin_user.id
        )
        db_session.add(document)
        db_session.commit()
        db_session.refresh(document)
        
        response = client.post(
            f"/api/documents/{document.id}/approve",
            headers=quality_manager_auth_headers
        )
        
        assert response.status_code == 200
        db_session.refresh(document)
        assert document.status == DocumentStatus.APPROVED
    
    def test_approve_document_as_technical_manager(self, client, technical_manager_auth_headers, db_session, create_admin_user):
        """Test document approval fails for technical manager"""
        document = Document(
            document_number="DOC-APPROVE-TM",
            title="Document to Approve",
            document_type=DocumentType.PROCEDURE,
            version="1.0",
            status=DocumentStatus.IN_REVIEW,
            created_by_id=create_admin_user.id
        )
        db_session.add(document)
        db_session.commit()
        db_session.refresh(document)
        
        response = client.post(
            f"/api/documents/{document.id}/approve",
            headers=technical_manager_auth_headers
        )
        
        assert response.status_code == 403
    
    def test_approve_document_as_regular_user(self, client, regular_user_auth_headers, create_test_document):
        """Test document approval fails for regular user"""
        response = client.post(
            f"/api/documents/{create_test_document.id}/approve",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 403
    
    def test_approve_document_not_found(self, client, admin_auth_headers):
        """Test approve document with non-existent ID"""
        response = client.post(
            "/api/documents/99999/approve",
            headers=admin_auth_headers
        )
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Document not found"
    
    def test_approve_document_without_auth(self, client, create_test_document):
        """Test approve document fails without authentication"""
        response = client.post(f"/api/documents/{create_test_document.id}/approve")
        
        assert response.status_code in [401, 403]


class TestCreateDocumentRevisionEndpoint:
    """Tests for POST /api/documents/{document_id}/revisions endpoint"""
    
    def test_create_revision_as_admin(self, client, admin_auth_headers, create_test_document, db_session):
        """Test successful revision creation as admin"""
        revision_data = {
            "version": "2.0",
            "changes_summary": "Updated procedures and corrected typos"
        }
        # Note: Your route has /api/documents twice due to router prefix
        response = client.post(
            f"/api/documents/{create_test_document.id}/revisions",
            json=revision_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["version"] == revision_data["version"]
        assert data["changes_summary"] == revision_data["changes_summary"]
        assert data["document_id"] == create_test_document.id
        assert "revised_by_id" in data
        
        db_session.refresh(create_test_document)
        assert create_test_document.version == revision_data["version"]
        assert create_test_document.status == DocumentStatus.IN_REVIEW
    
    def test_create_revision_as_quality_manager(self, client, quality_manager_auth_headers, db_session, create_admin_user):
        """Test successful revision creation as quality manager"""
        document = Document(
            document_number="DOC-REV-QM",
            title="Document for Revision",
            document_type=DocumentType.PROCEDURE,
            version="1.0",
            status=DocumentStatus.APPROVED,
            created_by_id=create_admin_user.id
        )
        db_session.add(document)
        db_session.commit()
        db_session.refresh(document)
        
        revision_data = {
            "version": "1.1",
            "changes_summary": "Minor updates"
        }
        response = client.post(
            f"/api/documents/{document.id}/revisions",
            json=revision_data,
            headers=quality_manager_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["version"] == revision_data["version"]
    
    def test_create_revision_as_technical_manager(self, client, technical_manager_auth_headers, db_session, create_admin_user):
        """Test successful revision creation as technical manager"""
        document = Document(
            document_number="DOC-REV-TM",
            title="Document for Revision",
            document_type=DocumentType.PROCEDURE,
            version="1.0",
            status=DocumentStatus.APPROVED,
            created_by_id=create_admin_user.id
        )
        db_session.add(document)
        db_session.commit()
        db_session.refresh(document)
        
        revision_data = {
            "version": "1.1",
            "changes_summary": "Technical updates"
        }
        response = client.post(
            f"/api/documents/{document.id}/revisions",
            json=revision_data,
            headers=technical_manager_auth_headers
        )
        
        assert response.status_code == 200
    
    def test_create_revision_as_regular_user(self, client, regular_user_auth_headers, create_test_document):
        """Test revision creation fails for regular user"""
        revision_data = {
            "version": "2.0",
            "changes_summary": "Unauthorized revision"
        }
        response = client.post(
            f"/api/documents/{create_test_document.id}/revisions",
            json=revision_data,
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 403
    
    def test_create_revision_document_not_found(self, client, admin_auth_headers):
        """Test create revision with non-existent document ID"""
        revision_data = {
            "version": "2.0",
            "changes_summary": "Updates"
        }
        response = client.post(
            "/api/documents/99999/revisions",
            json=revision_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_create_revision_missing_fields(self, client, admin_auth_headers, create_test_document):
        """Test revision creation with missing required fields"""
        incomplete_data = {"version": "2.0"}
        response = client.post(
            f"/api/documents/{create_test_document.id}/revisions",
            json=incomplete_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 422
    
    def test_create_revision_without_auth(self, client, create_test_document):
        """Test create revision fails without authentication"""
        revision_data = {
            "version": "2.0",
            "changes_summary": "Updates"
        }
        response = client.post(
            f"/api/documents/{create_test_document.id}/revisions",
            json=revision_data
        )
        
        assert response.status_code in [401, 403]


class TestIntegrationScenarios:
    """Integration tests for complete document workflows"""
    
    def test_complete_document_lifecycle(self, client, admin_auth_headers, quality_manager_auth_headers, sample_document_data, db_session):
        """Test complete document lifecycle: create -> update -> approve -> revise"""
        # Create document
        create_response = client.post(
            "/api/documents",
            json=sample_document_data,
            headers=admin_auth_headers
        )
        assert create_response.status_code == 200
        document_id = create_response.json()["id"]
        
        # Update document
        update_data = {"description": "Updated description for review"}
        update_response = client.put(
            f"/api/documents/{document_id}",
            json=update_data,
            headers=admin_auth_headers
        )
        assert update_response.status_code == 200
        
        # Approve document
        approve_response = client.post(
            f"/api/documents/{document_id}/approve",
            headers=quality_manager_auth_headers
        )
        assert approve_response.status_code == 200
        
        # Create revision
        revision_data = {
            "version": "2.0",
            "changes_summary": "Major update after approval"
        }
        revision_response = client.post(
            f"/api/documents/{document_id}/revisions",
            json=revision_data,
            headers=admin_auth_headers
        )
        assert revision_response.status_code == 200
        
        # Verify final state
        get_response = client.get(
            f"/api/documents/{document_id}",
            headers=admin_auth_headers
        )
        assert get_response.status_code == 200
        final_doc = get_response.json()
        assert final_doc["version"] == "2.0"
        assert final_doc["status"] == DocumentStatus.IN_REVIEW
    
    def test_document_filtering_workflow(self, client, admin_auth_headers, db_session, create_admin_user):
        """Test document creation and filtering workflow"""
        # Create multiple documents with different types and statuses
        documents = [
            {
                "document_number": "DOC-PROC-001",
                "title": "Procedure 1",
                "document_type": DocumentType.PROCEDURE,
                "version": "1.0",
                "status": DocumentStatus.DRAFT
            },
            {
                "document_number": "DOC-PROC-002",
                "title": "Procedure 2",
                "document_type": DocumentType.PROCEDURE,
                "version": "1.0",
                "status": DocumentStatus.APPROVED
            },
            {
                "document_number": "DOC-POLICY-001",
                "title": "Policy 1",
                "document_type": DocumentType.POLICY,
                "version": "1.0",
                "status": DocumentStatus.DRAFT
            }
        ]
        
        for doc_data in documents:
            client.post("/api/documents", json=doc_data, headers=admin_auth_headers)
        
        # Test filtering by type
        proc_response = client.get(
            f"/api/documents?document_type={DocumentType.PROCEDURE.value}",
            headers=admin_auth_headers
        )
        assert proc_response.status_code == 200
        proc_docs = proc_response.json()
        assert len([d for d in proc_docs if d["document_type"] == DocumentType.PROCEDURE.value]) >= 2
        
