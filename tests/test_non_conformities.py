import pytest
from datetime import date, timedelta
# Import necessary models and enums from your application
# 🎯 CRITICAL FIX: Added Role and RoleUser to imports
from app.models import NonConformity, NonConformityStatus, NonConformitySeverity, User, RoleType, Role, RoleUser 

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



# --- FIXTURES ---

@pytest.fixture
def sample_nc_data(create_admin_user):
    """Sample data for NonConformity creation (using correct date/enum types)"""
    return {
        "nc_number": "NC-2025-001",
        "title": "Missing Calibration Record",
        "description": "Pressure gauge calibration certificate missing for equipment XYZ.",
        "severity": NonConformitySeverity.MAJOR.value,
        "status": NonConformityStatus.OPEN.value,
        "source": "Internal Audit",
        "department": "Production",
        "process": "Measurement Control",
        "detected_date": date.today(),
        "responsible_person_id": create_admin_user.id
    }

@pytest.fixture
def create_test_nc(db_session, create_admin_user, sample_nc_data):
    """Creates a test NonConformity object in the database."""
    # Note: responsible_person_id must be a valid User ID
    nc = NonConformity(**sample_nc_data)
    db_session.add(nc)
    db_session.commit()
    db_session.refresh(nc)
    return nc

# Helper function to prepare date objects for JSON serialization
def prepare_nc_json(data):
    """Converts date objects in the fixture to ISO-formatted strings for JSON."""
    return {
        k: v.isoformat() if isinstance(v, date) else v 
        for k, v in data.items()
    }


# --- TEST SUITE ---

class TestCreateNonConformityEndpoint:
    """Tests for POST /api/non-conformities"""

    def test_create_nc_success(self, client, admin_auth_headers, sample_nc_data):
        """Test successful creation of a non-conformity."""
        json_payload = prepare_nc_json(sample_nc_data)
        
        response = client.post(
            "/api/non-conformities",
            json=json_payload,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["nc_number"] == sample_nc_data["nc_number"]
        assert data["status"] == NonConformityStatus.OPEN.value
        assert data["responsible_person_id"] == sample_nc_data["responsible_person_id"]

    def test_create_nc_unauthorized(self, client, sample_nc_data):
        """Test creation fails without authentication."""
        json_payload = prepare_nc_json(sample_nc_data)
        
        response = client.post(
            "/api/non-conformities",
            json=json_payload
        )
        
        assert response.status_code == 403

    def test_create_nc_missing_required_field(self, client, admin_auth_headers, sample_nc_data):
        """Test creation fails when a required field (like title) is missing."""
        invalid_data = sample_nc_data.copy()
        invalid_data.pop("title") # title is required in the ORM/Schema
        json_payload = prepare_nc_json(invalid_data)

        response = client.post(
            "/api/non-conformities",
            json=json_payload,
            headers=admin_auth_headers
        )

        assert response.status_code == 422
        assert "title" in response.json()["detail"][0]["loc"]


# ---

class TestListNonConformityEndpoint:
    """Tests for GET /api/non-conformities"""

    def test_list_nc_success(self, client, admin_auth_headers, create_test_nc):
        """Test successful listing of non-conformities."""
        response = client.get(
            "/api/non-conformities",
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert any(nc["id"] == create_test_nc.id for nc in data)

    def test_list_nc_filter_by_status(self, client, admin_auth_headers, create_test_nc, db_session):
        """Test filtering non-conformities by status."""
        
        # 1. Create a second NC with status 'CLOSED'
        nc_closed = NonConformity(
            nc_number="NC-2025-002",
            title="Closed NC",
            description="Test closed NC.",
            severity=NonConformitySeverity.MINOR.value,
            status=NonConformityStatus.CLOSED.value,
            detected_date=date.today(),
            responsible_person_id=create_test_nc.responsible_person_id # Use the same ID
        )
        db_session.add(nc_closed)
        db_session.commit()

        # 2. Query for CLOSED status
        response = client.get(
            f"/api/non-conformities?status={NonConformityStatus.CLOSED.value}",
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(nc["status"] == NonConformityStatus.CLOSED.value for nc in data)
        assert any(nc["id"] == nc_closed.id for nc in data)
        assert not any(nc["id"] == create_test_nc.id for nc in data) # Ensure the OPEN one is not included


# ---

class TestUpdateNonConformityEndpoint:
    """Tests for PUT /api/non-conformities/{nc_id}"""

    def test_update_nc_success(self, client, admin_auth_headers, create_test_nc):
        """Test successful update of a non-conformity."""
        update_data = {
            "status": NonConformityStatus.CORRECTIVE_ACTION.value,
            "root_cause_analysis": "Equipment failure due to poor maintenance."
        }
        
        response = client.put(
            f"/api/non-conformities/{create_test_nc.id}",
            json=update_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == create_test_nc.id
        assert data["status"] == NonConformityStatus.CORRECTIVE_ACTION.value
        assert data["root_cause_analysis"] == update_data["root_cause_analysis"]
        assert data["nc_number"] == create_test_nc.nc_number # Ensure other fields are preserved

    def test_update_nc_not_found(self, client, admin_auth_headers):
        """Test update fails if non-conformity ID is not found."""
        update_data = {"status": NonConformityStatus.CLOSED.value}
        
        response = client.put(
            "/api/non-conformities/99999",
            json=update_data,
            headers=admin_auth_headers
        )
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Not found"
    
    def test_update_nc_unauthorized(self, client, create_test_nc):
        """Test update fails without authentication."""
        update_data = {"status": NonConformityStatus.CLOSED.value}
        
        response = client.put(
            f"/api/non-conformities/{create_test_nc.id}",
            json=update_data
        )
        
        assert response.status_code == 403