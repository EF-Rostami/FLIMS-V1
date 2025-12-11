import pytest
from datetime import date, timedelta
from sqlalchemy.orm import Session
# Import all necessary models, including those used for filtering statuses
from app.models import (
    User, Document, DocumentStatus, NonConformity, NonConformityStatus, 
    Audit, ChangeRequest, ChangeRequestStatus, CustomerFeedback,
    Role, RoleUser, RoleType, NonConformitySeverity # Include user/role models for fixtures
)
from app.utils.security import get_password_hash 
# Assuming necessary user/auth fixtures (like admin_auth_headers) are available.

# --- CORE USER AND AUTH FIXTURES (Self-Contained) ---

@pytest.fixture
def create_admin_user(db_session):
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
def admin_auth_headers(create_admin_user, client):
    login_response = client.post("/auth/login", json={"email": "admin@example.com", "password": "AdminPass123!"})
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}

@pytest.fixture
def create_auditor_user(db_session):
    user = User(
        email="auditor@example.com",
        firstName="Audit",
        lastName="User",
        password_hash=get_password_hash("AuditorPass123!"),
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    role = db_session.query(Role).filter(Role.name == RoleType.AUDITOR).first()
    if not role:
        role = Role(name=RoleType.AUDITOR)
        db_session.add(role)
        db_session.commit()
        db_session.refresh(role)
    role_user = RoleUser(user_id=user.id, role_id=role.id)
    db_session.add(role_user)
    db_session.commit()
    return user

@pytest.fixture
def auditor_auth_headers(create_auditor_user, client):
    login_response = client.post("/auth/login", json={"email": "auditor@example.com", "password": "AuditorPass123!"})
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}

@pytest.fixture
def create_regular_user(db_session):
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
def regular_user_auth_headers(create_regular_user, client):
    login_response = client.post("/auth/login", json={"email": "user@example.com", "password": "UserPass123!"})
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}




# --- HELPER FIXTURES FOR DASHBOARD DATA SETUP ---

@pytest.fixture
def setup_dashboard_data(db_session: Session, create_admin_user):
    """
    Sets up a predictable set of data across all relevant models 
    to verify dashboard stats.
    """
    admin_id = create_admin_user.id
    
    # --- 1. DOCUMENTS ---
    # Total: 3 (1 Approved, 1 In_Review, 1 Draft)
    db_session.add(Document(document_number="DOC-001", title="Approved Proc", document_type="procedure", status=DocumentStatus.APPROVED, created_by_id=admin_id))
    db_session.add(Document(document_number="DOC-002", title="Review Form", document_type="form", status=DocumentStatus.IN_REVIEW, created_by_id=admin_id))
    db_session.add(Document(document_number="DOC-003", title="Draft Policy", document_type="policy", status=DocumentStatus.DRAFT, created_by_id=admin_id))

    # --- 2. NON-CONFORMITIES ---
    # Total: 3 (2 Open/Investigating (Not Closed), 1 Closed)
    db_session.add(NonConformity(nc_number="NC-001", title="Open Issue", description="...", severity=NonConformitySeverity.MAJOR.value, status=NonConformityStatus.OPEN.value, detected_date=date.today()))
    db_session.add(NonConformity(nc_number="NC-002", title="Investigating Issue", description="...", severity=NonConformitySeverity.MINOR.value, status=NonConformityStatus.INVESTIGATING.value, detected_date=date.today()))
    db_session.add(NonConformity(nc_number="NC-003", title="Closed Issue", description="...", severity=NonConformitySeverity.MINOR.value, status=NonConformityStatus.CLOSED.value, detected_date=date.today()))

    # --- 3. AUDITS ---
    # Total: 2 (1 Planned (Active), 1 Completed)
    db_session.add(Audit(audit_number="A-001", title="Active Audit", audit_type="internal", scope="...", status="planned", planned_date=date.today(), lead_auditor_id=admin_id))
    db_session.add(Audit(audit_number="A-002", title="Finished Audit", audit_type="external", scope="...", status="completed", planned_date=date.today(), lead_auditor_id=admin_id))

    # --- 4. CHANGE REQUESTS ---
    # Total: 2 (1 Submitted (Pending), 1 Approved)
    db_session.add(ChangeRequest(request_number="CR-001", title="Pending Change", description="...", justification="...", requested_by_id=admin_id, status=ChangeRequestStatus.SUBMITTED))
    db_session.add(ChangeRequest(request_number="CR-002", title="Approved Change", description="...", justification="...", requested_by_id=admin_id, status=ChangeRequestStatus.APPROVED))

    # --- 5. CUSTOMER FEEDBACK ---
    # Total: 2 (1 Open, 1 Closed)
    db_session.add(CustomerFeedback(feedback_number="CF-001", customer_name="Cust A", feedback_date=date.today(), description="Good service.", feedback_type="compliment", status="open"))
    db_session.add(CustomerFeedback(feedback_number="CF-002", customer_name="Cust B", feedback_date=date.today(), description="Resolved issue.", feedback_type="complaint", status="closed"))

    db_session.commit()
    return {
        "total_documents": 3,
        "documents_for_review": 1,
        "open_non_conformities": 2, # OPEN, INVESTIGATING
        "active_audits": 1, # PLANNED
        "pending_changes": 1, # SUBMITTED
        "open_customer_feedback": 1, # OPEN
    }


# --- TEST CLASS ---

class TestQMSDashboardEndpoint:
    """Tests for GET /api/qms_dashboard/stats endpoint"""

    def test_get_dashboard_stats_success(self, client, admin_auth_headers, setup_dashboard_data):
        """
        Test successful retrieval of dashboard statistics and verification of counts
        against the fixture data.
        """
        expected_data = setup_dashboard_data
        
        response = client.get(
            "/api/qms_dashboard/stats",
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify the total document count
        assert data["total_documents"] == expected_data["total_documents"]
        
        # Verify documents for review (status == IN_REVIEW)
        assert data["documents_for_review"] == expected_data["documents_for_review"]
        
        # Verify open NCs (status != CLOSED)
        assert data["open_non_conformities"] == expected_data["open_non_conformities"]
        
        # Verify active audits (status == 'planned')
        assert data["active_audits"] == expected_data["active_audits"]
        
        # Verify pending changes (status == 'SUBMITTED')
        assert data["pending_changes"] == expected_data["pending_changes"]
        
        # Verify open customer feedback (status == 'open')
        assert data["open_customer_feedback"] == expected_data["open_customer_feedback"]

    def test_get_dashboard_stats_unauthorized(self, client):
        """Test retrieval fails without authentication."""
        response = client.get("/api/qms_dashboard/stats")
        
        # Dashboard access requires authentication, should fail with 401 or 403
        # Based on previous tests, your app uses 403 for unauthorized access to secured endpoints
        assert response.status_code == 403