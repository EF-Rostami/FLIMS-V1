import pytest
from datetime import date, timedelta
import enum # Added missing enum import for AuditType/RoleType/NonConformitySeverity models
from app.models import Audit, User, RoleType, AuditType, AuditFinding, Role, RoleUser, NonConformitySeverity
from app.utils.security import get_password_hash 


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


# --- AUDIT SPECIFIC FIXTURES AND HELPERS ---

# Helper function for JSON serialization (Fix for JSON errors)
def prepare_audit_json(data):
    """Converts date objects in the fixture to ISO-formatted strings for JSON serialization."""
    return {
        k: v.isoformat() if isinstance(v, date) else v 
        for k, v in data.items()
    }

@pytest.fixture
def sample_audit_data(create_admin_user):
    """Sample audit data for creation - FINAL FIX: Correct ORM KEYWORD NAMES"""
    return {
        "audit_number": "AUD-2025-01",
        "title": "Internal System Audit",
        "audit_type": AuditType.INTERNAL.value,
        "scope": "Review of documentation process",
        
        # 🎯 CRITICAL FINAL FIX: Reverting to 'planned_date' and 'actual_date'
        "planned_date": date.today(), 
        "actual_date": date.today() + timedelta(days=2),
        
        "status": "planned",
        "areas_audited": ["Documentation", "Training"],
        "iso_clauses": ["7.5", "7.2"]
    }

@pytest.fixture
def create_test_audit(db_session, create_admin_user, sample_audit_data):
    """Create a test audit in the database using fixed keyword names"""
    audit = Audit(
        **sample_audit_data,
        lead_auditor_id=create_admin_user.id
    )
    db_session.add(audit)
    db_session.commit()
    db_session.refresh(audit)
    return audit

@pytest.fixture
def sample_finding_data(create_admin_user):
    """Sample audit finding data for creation - FIX SCHEMA VALIDATION"""
    return {
        "finding_number": "F-2025-001",
        "description": "Equipment XYZ calibration record not found.",
        "finding_type": "Minor Non-Conformity", 
        "severity": NonConformitySeverity.MAJOR.value, 
        "iso_clause": "7.1.5",
        "responsible_person": f"{create_admin_user.firstName} {create_admin_user.lastName}"
    }


# --- TEST CLASSES ---

class TestCreateAuditEndpoint:
    """Tests for POST /api/audits endpoint"""
    
    def test_create_audit_as_admin(self, client, sample_audit_data, admin_auth_headers):
        json_payload = prepare_audit_json(sample_audit_data)
        response = client.post(
            "/api/audits",
            json=json_payload,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["audit_number"] == sample_audit_data["audit_number"]
        assert data["lead_auditor_id"] is not None
    
    def test_create_audit_as_auditor(self, client, sample_audit_data, auditor_auth_headers):
        json_payload = prepare_audit_json(sample_audit_data)
        response = client.post(
            "/api/audits",
            json=json_payload,
            headers=auditor_auth_headers
        )
        
        assert response.status_code == 200
        assert response.json()["audit_type"] == sample_audit_data["audit_type"]

    def test_create_audit_as_regular_user_fails(self, client, sample_audit_data, regular_user_auth_headers):
        json_payload = prepare_audit_json(sample_audit_data)
        response = client.post(
            "/api/audits",
            json=json_payload,
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 403
    
    def test_create_audit_missing_fields(self, client, admin_auth_headers):
        incomplete_data = {
            "audit_number": "AUD-2025-02",
            "audit_type": AuditType.EXTERNAL.value,
            "planned_date": date.today(), 
        }

        # 🎯 FIX: Run the data through the helper function to stringify the date
        json_payload = prepare_audit_json(incomplete_data)
        response = client.post(
            "/api/audits",
            json=json_payload,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 422


class TestListAndGetAuditEndpoints:
    """Tests for GET /api/audits and GET /api/audits/{audit_id} endpoints"""
    
    def test_list_audits_success(self, client, regular_user_auth_headers, create_test_audit):
        """Test successful audit listing by any active user"""
        response = client.get("/api/audits", headers=regular_user_auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_list_audits_with_type_filter(self, client, regular_user_auth_headers, db_session, create_admin_user):
        """Test audit listing with audit type filter"""
        audit_ext = Audit(
            audit_number="AUD-EXT-01",
            title="External Cert Audit",
            audit_type=AuditType.EXTERNAL.value,
            scope="Full system",
            planned_date=date.today(), # CRITICAL FIX APPLIED
            status="completed",
            lead_auditor_id=create_admin_user.id
        )
        db_session.add(audit_ext)
        db_session.commit()
        
        response = client.get(
            f"/api/audits?audit_type={AuditType.EXTERNAL.value}",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert any(audit["audit_number"] == audit_ext.audit_number for audit in data)
        assert all(audit["audit_type"] == AuditType.EXTERNAL.value for audit in data)
        
    def test_get_audit_success(self, client, regular_user_auth_headers, create_test_audit):
        """Test successful retrieval of single audit"""
        response = client.get(
            f"/api/audits/{create_test_audit.id}",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == create_test_audit.id
    
    def test_get_audit_not_found(self, client, regular_user_auth_headers):
        response = client.get("/api/audits/99999", headers=regular_user_auth_headers)
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Audit not found"


class TestUpdateAuditEndpoint:
    """Tests for PUT /api/audits/{audit_id} endpoint"""
    
    def test_update_audit_as_admin(self, client, admin_auth_headers, create_test_audit):
        update_data = {
            "title": "Revised System Audit",
            "status": "in_progress"
        }
        response = client.put(
            f"/api/audits/{create_test_audit.id}",
            json=update_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == update_data["title"]
    
    def test_update_audit_as_regular_user_fails(self, client, regular_user_auth_headers, create_test_audit):
        update_data = {"status": "completed"}
        response = client.put(
            f"/api/audits/{create_test_audit.id}",
            json=update_data,
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 403
    
    def test_update_audit_not_found(self, client, admin_auth_headers):
        update_data = {"title": "Not Found Update"}
        response = client.put(
            "/api/audits/99999",
            json=update_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 404


class TestAuditFindingsEndpoints:
    """Tests for POST /api/audits/{audit_id}/findings and GET /api/audits/{audit_id}/findings"""

    def test_create_finding_success(self, client, admin_auth_headers, create_test_audit, sample_finding_data):
        """Test successful creation of a finding for an audit"""
        response = client.post(
            f"/api/audits/{create_test_audit.id}/findings",
            json=sample_finding_data,
            headers=admin_auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["audit_id"] == create_test_audit.id
    
    def test_create_finding_audit_not_found(self, client, admin_auth_headers, sample_finding_data):
        """Test create finding fails if audit ID is not found (422 fixed)"""
        response = client.post(
            "/api/audits/99999/findings",
            json=sample_finding_data,
            headers=admin_auth_headers
        )
        assert response.status_code == 404
        assert "Audit not found" in response.json()["detail"]

    def test_create_finding_unauthorized(self, client, regular_user_auth_headers, create_test_audit, sample_finding_data):
        """Test create finding fails for unauthorized user"""
        response = client.post(
            f"/api/audits/{create_test_audit.id}/findings",
            json=sample_finding_data,
            headers=regular_user_auth_headers
        )
        assert response.status_code == 403

    def test_list_findings_success(self, client, regular_user_auth_headers, create_test_audit, db_session, sample_finding_data):
        """Test successful listing of findings for a specific audit"""
        db_finding = AuditFinding(audit_id=create_test_audit.id, **sample_finding_data)
        db_session.add(db_finding)
        db_session.commit()
        db_session.refresh(db_finding)

        response = client.get(
            f"/api/audits/{create_test_audit.id}/findings",
            headers=regular_user_auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_list_findings_for_audit_with_no_findings(self, client, regular_user_auth_headers, db_session, create_admin_user):
        """Test listing findings for an audit that has no findings"""
        # Create a new audit without findings
        no_finding_audit = Audit(
            audit_number="AUD-NF-01",
            title="No Finding Audit",
            audit_type=AuditType.INTERNAL.value,
            scope="Empty scope",
            planned_date=date.today(), # CRITICAL FIX APPLIED
            status="planned",
            lead_auditor_id=create_admin_user.id
        )
        db_session.add(no_finding_audit)
        db_session.commit()
        db_session.refresh(no_finding_audit)
        
        response = client.get(
            f"/api/audits/{no_finding_audit.id}/findings",
            headers=regular_user_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data == []