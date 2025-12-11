# tests/test_calibration.py

import pytest
from datetime import date, timedelta
from app.models.auth import User
from app.models.equipment import Equipment, Calibration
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
    """Override authentication for all calibration tests"""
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
def test_equipment(db_session, test_user):
    """Create test equipment"""
    equipment = Equipment(
        equipment_id="EQ-001",
        name="HPLC System",
        manufacturer="Agilent",
        model="1260",
        serial_number="SN123456",
        category="Analytical",
        location="Lab 101",
        purchase_date=date(2023, 1, 1),
        warranty_expiry=date(2026, 1, 1),
        status="operational",
        calibration_frequency_days=365,
        maintenance_frequency_days=180,
        intermediate_check_frequency_days=90,
        created_by=test_user.id
    )
    db_session.add(equipment)
    db_session.commit()
    db_session.refresh(equipment)
    return equipment

@pytest.fixture
def calibration_payload(test_equipment):
    """Sample calibration payload"""
    return {
        "equipment_id": test_equipment.id,
        "calibration_date": str(date.today()),
        "next_calibration_date": str(date.today() + timedelta(days=365)),
        "external_provider": None,
        "certificate_number": "CERT-2024-001",
        "status": "passed",
        "standard_used": "ISO/IEC 17025",
        "measurement_uncertainty": "±0.01",
        "temperature": 23.5,
        "humidity": 45.0,
        "results": "All parameters within specifications",
        "deviations": None,
        "corrections_applied": None,
        "notes": "Annual calibration"
    }

@pytest.fixture
def test_calibration(db_session, test_equipment, test_user):
    """Create a test calibration record"""
    calibration = Calibration(
        equipment_id=test_equipment.id,
        calibration_date=date.today() - timedelta(days=30),
        next_calibration_date=date.today() + timedelta(days=335),
        performed_by=test_user.id,
        certificate_number="CERT-2024-001",
        status="passed",
        standard_used="ISO/IEC 17025",
        measurement_uncertainty="±0.01",
        temperature=23.5,
        humidity=45.0,
        results="All parameters OK"
    )
    db_session.add(calibration)
    db_session.commit()
    db_session.refresh(calibration)
    return calibration

# ---------------------------
# Test Cases
# ---------------------------
def test_create_calibration(client, test_user, test_equipment, calibration_payload):
    """Test creating a new calibration record"""
    response = client.post("/api/calibrations/", json=calibration_payload)
    assert response.status_code == 201
    
    data = response.json()
    assert data["equipment_id"] == test_equipment.id
    assert data["status"] == "passed"
    assert data["certificate_number"] == "CERT-2024-001"
    assert data["performed_by"] == test_user.id

def test_create_calibration_invalid_equipment(client, test_user, calibration_payload):
    """Test creating calibration with non-existent equipment"""
    calibration_payload["equipment_id"] = 9999
    response = client.post("/api/calibrations/", json=calibration_payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Equipment not found"

def test_get_all_calibrations(client, test_user, test_calibration):
    """Test retrieving all calibrations"""
    response = client.get("/api/calibrations/")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["id"] == test_calibration.id

def test_get_calibrations_with_filters(client, test_user, test_equipment, test_calibration):
    """Test filtering calibrations by equipment and status"""
    # Filter by equipment
    response = client.get(f"/api/calibrations/?equipment_id={test_equipment.id}")
    assert response.status_code == 200
    data = response.json()
    assert all(cal["equipment_id"] == test_equipment.id for cal in data)
    
    # Filter by status
    response = client.get("/api/calibrations/?status_filter=passed")
    assert response.status_code == 200
    data = response.json()
    assert all(cal["status"] == "passed" for cal in data)

def test_get_calibration_by_id(client, test_user, test_calibration):
    """Test retrieving a specific calibration"""
    response = client.get(f"/api/calibrations/{test_calibration.id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == test_calibration.id
    assert data["certificate_number"] == "CERT-2024-001"

def test_get_calibration_not_found(client, test_user):
    """Test retrieving non-existent calibration"""
    response = client.get("/api/calibrations/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Calibration not found"

def test_update_calibration(client, test_user, test_calibration):
    """Test updating a calibration record"""
    update_payload = {
        "status": "failed",
        "results": "Out of specification",
        "corrections_applied": "Equipment needs recalibration"
    }
    
    response = client.put(f"/api/calibrations/{test_calibration.id}", json=update_payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "failed"
    assert data["results"] == "Out of specification"

def test_update_calibration_not_found(client, test_user):
    """Test updating non-existent calibration"""
    update_payload = {"status": "passed"}
    response = client.put("/api/calibrations/9999", json=update_payload)
    assert response.status_code == 404

def test_delete_calibration(client, test_user, test_calibration):
    """Test deleting a calibration record"""
    calibration_id = test_calibration.id
    
    response = client.delete(f"/api/calibrations/{calibration_id}")
    assert response.status_code == 204
    
    # Verify deletion
    response = client.get(f"/api/calibrations/{calibration_id}")
    assert response.status_code == 404

def test_delete_calibration_not_found(client, test_user):
    """Test deleting non-existent calibration"""
    response = client.delete("/api/calibrations/9999")
    assert response.status_code == 404

def test_get_equipment_calibration_history(client, test_user, test_equipment, db_session):
    """Test retrieving calibration history for equipment"""
    # Create multiple calibration records
    for i in range(3):
        calibration = Calibration(
            equipment_id=test_equipment.id,
            calibration_date=date.today() - timedelta(days=i*30),
            next_calibration_date=date.today() + timedelta(days=365-i*30),
            performed_by=test_user.id,
            certificate_number=f"CERT-2024-00{i+1}",
            status="passed",
            results="OK"
        )
        db_session.add(calibration)
    db_session.commit()
    
    response = client.get(f"/api/calibrations/equipment/{test_equipment.id}/history")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 3
    # Should be ordered by date descending (most recent first)
    assert data[0]["calibration_date"] >= data[1]["calibration_date"]

def test_calibration_updates_equipment_status(client, test_user, test_equipment, calibration_payload, db_session):
    """Test that calibration updates equipment status"""
    # Set equipment to calibration_due
    test_equipment.status = "calibration_due"
    db_session.commit()
    
    # Create passing calibration
    calibration_payload["status"] = "passed"
    response = client.post("/api/calibrations/", json=calibration_payload)
    assert response.status_code == 201
    
    # Check equipment status updated to operational
    db_session.refresh(test_equipment)
    assert test_equipment.status == "operational"

def test_failed_calibration_updates_equipment_status(client, test_user, test_equipment, calibration_payload, db_session):
    """Test that failed calibration marks equipment as out_of_service"""
    calibration_payload["status"] = "failed"
    response = client.post("/api/calibrations/", json=calibration_payload)
    assert response.status_code == 201
    
    # Check equipment status updated to out_of_service
    db_session.refresh(test_equipment)
    assert test_equipment.status == "out_of_service"

def test_calibration_updates_equipment_dates(client, test_user, test_equipment, calibration_payload, db_session):
    """Test that calibration updates equipment calibration dates"""
    response = client.post("/api/calibrations/", json=calibration_payload)
    assert response.status_code == 201
    
    db_session.refresh(test_equipment)
    assert test_equipment.last_calibration_date == date.today()
    assert test_equipment.next_calibration_date == date.today() + timedelta(days=365)

def test_pagination(client, test_user, test_equipment, db_session):
    """Test pagination for calibrations list"""
    # Create 15 calibrations
    for i in range(15):
        calibration = Calibration(
            equipment_id=test_equipment.id,
            calibration_date=date.today() - timedelta(days=i),
            performed_by=test_user.id,
            certificate_number=f"CERT-{i}",
            status="passed",
            results="OK"
        )
        db_session.add(calibration)
    db_session.commit()
    
    # Test with limit
    response = client.get("/api/calibrations/?skip=0&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 10
    
    # Test skip
    response = client.get("/api/calibrations/?skip=10&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5