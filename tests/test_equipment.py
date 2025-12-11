# tests/test_equipment.py

import pytest
from datetime import date
from app.models.auth import User
from app.models.equipment import Equipment
from app.dependencies import get_current_active_user

# ---------------------------
# Mock current user for authentication
# ---------------------------
def override_get_current_user():
    return User(
        id=1, 
        username="testuser", 
        email="test@example.com",
        firstName="Test",
        lastName="User",
        is_active=True
    )

# ---------------------------
# Fixtures
# ---------------------------
@pytest.fixture(autouse=True)
def mock_auth(client):
    """Override authentication for all equipment tests"""
    from app.main import app
    app.dependency_overrides[get_current_active_user] = override_get_current_user
    yield
    app.dependency_overrides.clear()

@pytest.fixture
def test_user(db_session):
    """Create a test user in the database"""
    user = User(
        id=1,
        username="testuser",
        email="test@example.com",
        firstName="Test",
        lastName="User",
        password_hash="hashed_password",
        is_active=True,
        is_verified=False
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def equipment_payload():
    return {
        "equipment_id": "EQ-001",
        "name": "HPLC Test",
        "manufacturer": "Agilent",
        "model": "1260 Infinity II",
        "serial_number": "SN123456",
        "category": "Analytical",
        "location": "Lab 101",
        "purchase_date": str(date(2023, 1, 1)),
        "warranty_expiry": str(date(2026, 1, 1)),
        "status": "operational",
        "calibration_frequency_days": 365,
        "maintenance_frequency_days": 180,
        "intermediate_check_frequency_days": 90,
        "specifications": "UV Detector",
        "notes": "Test equipment"
    }

# ---------------------------
# Test cases
# ---------------------------
def test_create_equipment(client, test_user, equipment_payload):
    response = client.post("/api/equipment/", json=equipment_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["equipment_id"] == "EQ-001"
    assert data["name"] == "HPLC Test"

def test_get_all_equipment(client, test_user, equipment_payload):
    # First create an equipment
    client.post("/api/equipment/", json=equipment_payload)
    
    response = client.get("/api/equipment/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_get_equipment_by_id(client, test_user, equipment_payload):
    # Create equipment first
    create_response = client.post("/api/equipment/", json=equipment_payload)
    equipment_id = create_response.json()["id"]
    
    response = client.get(f"/api/equipment/{equipment_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["equipment_id"] == "EQ-001"

def test_get_equipment_by_code(client, test_user, equipment_payload):
    # Create equipment first
    client.post("/api/equipment/", json=equipment_payload)
    
    response = client.get("/api/equipment/by-code/EQ-001")
    assert response.status_code == 200
    data = response.json()  
    assert data["equipment_id"] == "EQ-001"