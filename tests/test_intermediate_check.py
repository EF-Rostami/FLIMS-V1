# tests/test_intermediate_check.py

import pytest
from datetime import date, timedelta
from app.models.auth import User
from app.models.equipment import Equipment, IntermediateCheck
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
    """Override authentication for all intermediate check tests"""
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
def check_payload(test_equipment):
    """Sample intermediate check payload"""
    return {
        "equipment_id": test_equipment.id,
        "check_date": str(date.today()),
        "next_check_date": str(date.today() + timedelta(days=90)),
        "functional_test_passed": True,
        "accuracy_check_passed": True,
        "visual_inspection_passed": True,
        "overall_status": "passed",
        "reference_value": 100.0,
        "measured_value": 100.2,
        "deviation": 0.2,
        "acceptable_range": "±0.5",
        "findings": "All checks passed",
        "corrective_actions": None,
        "notes": "Routine intermediate check"
    }

@pytest.fixture
def test_check(db_session, test_equipment, test_user):
    """Create a test intermediate check record"""
    check = IntermediateCheck(
        equipment_id=test_equipment.id,
        check_date=date.today() - timedelta(days=30),
        next_check_date=date.today() + timedelta(days=60),
        performed_by=test_user.id,
        functional_test_passed=True,
        accuracy_check_passed=True,
        visual_inspection_passed=True,
        overall_status="passed",
        reference_value=100.0,
        measured_value=100.1,
        deviation=0.1,
        acceptable_range="±0.5",
        findings="All checks passed"
    )
    db_session.add(check)
    db_session.commit()
    db_session.refresh(check)
    return check

# ---------------------------
# Test Cases
# ---------------------------
def test_create_intermediate_check(client, test_user, test_equipment, check_payload):
    """Test creating a new intermediate check record"""
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 201
    
    data = response.json()
    assert data["equipment_id"] == test_equipment.id
    assert data["overall_status"] == "passed"
    assert data["performed_by"] == test_user.id
    assert data["functional_test_passed"] == True

def test_create_check_invalid_equipment(client, test_user, check_payload):
    """Test creating check with non-existent equipment"""
    check_payload["equipment_id"] = 9999
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Equipment not found"

def test_create_check_updates_equipment_dates(client, test_user, test_equipment, check_payload, db_session):
    """Test that check updates equipment check dates"""
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 201
    
    db_session.refresh(test_equipment)
    assert test_equipment.last_intermediate_check_date == date.today()
    assert test_equipment.next_intermediate_check_date == date.today() + timedelta(days=90)

def test_failed_check_updates_equipment_status(client, test_user, test_equipment, check_payload, db_session):
    """Test that failed check marks equipment as out_of_service"""
    check_payload["overall_status"] = "failed"
    check_payload["functional_test_passed"] = False
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 201
    
    db_session.refresh(test_equipment)
    assert test_equipment.status == "out_of_service"

def test_passed_check_restores_equipment_status(client, test_user, test_equipment, check_payload, db_session):
    """Test that passed check restores equipment from out_of_service"""
    # First set equipment to out_of_service
    test_equipment.status = "out_of_service"
    db_session.commit()
    
    # Create passing check
    check_payload["overall_status"] = "passed"
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 201
    
    db_session.refresh(test_equipment)
    assert test_equipment.status == "operational"

def test_get_all_intermediate_checks(client, test_user, test_check):
    """Test retrieving all intermediate checks"""
    response = client.get("/api/intermediate-checks/")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["id"] == test_check.id

def test_get_checks_with_equipment_filter(client, test_user, test_equipment, test_check):
    """Test filtering checks by equipment"""
    response = client.get(f"/api/intermediate-checks/?equipment_id={test_equipment.id}")
    assert response.status_code == 200
    
    data = response.json()
    assert all(check["equipment_id"] == test_equipment.id for check in data)

def test_get_checks_with_status_filter(client, test_user, test_check):
    """Test filtering checks by status"""
    response = client.get("/api/intermediate-checks/?status_filter=passed")
    assert response.status_code == 200
    
    data = response.json()
    assert all(check["overall_status"] == "passed" for check in data)

def test_get_intermediate_check_by_id(client, test_user, test_check):
    """Test retrieving a specific intermediate check"""
    response = client.get(f"/api/intermediate-checks/{test_check.id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == test_check.id
    assert data["overall_status"] == "passed"

def test_get_check_not_found(client, test_user):
    """Test retrieving non-existent check"""
    response = client.get("/api/intermediate-checks/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Intermediate check not found"

def test_update_intermediate_check(client, test_user, test_check):
    """Test updating an intermediate check record"""
    update_payload = {
        "overall_status": "failed",
        "functional_test_passed": False,
        "findings": "Equipment drift detected",
        "corrective_actions": "Requires recalibration"
    }
    
    response = client.put(f"/api/intermediate-checks/{test_check.id}", json=update_payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["overall_status"] == "failed"
    assert data["functional_test_passed"] == False
    assert data["corrective_actions"] == "Requires recalibration"

def test_update_check_dates(client, test_user, test_equipment, test_check, db_session):
    """Test updating check dates updates equipment dates"""
    new_date = date.today()
    update_payload = {
        "check_date": str(new_date),
        "next_check_date": str(new_date + timedelta(days=90))
    }
    
    response = client.put(f"/api/intermediate-checks/{test_check.id}", json=update_payload)
    assert response.status_code == 200
    
    db_session.refresh(test_equipment)
    assert test_equipment.last_intermediate_check_date == new_date
    assert test_equipment.next_intermediate_check_date == new_date + timedelta(days=90)

def test_update_check_not_found(client, test_user):
    """Test updating non-existent check"""
    update_payload = {"overall_status": "passed"}
    response = client.put("/api/intermediate-checks/9999", json=update_payload)
    assert response.status_code == 404

def test_delete_intermediate_check(client, test_user, test_check):
    """Test deleting an intermediate check record"""
    check_id = test_check.id
    
    response = client.delete(f"/api/intermediate-checks/{check_id}")
    assert response.status_code == 204
    
    # Verify deletion
    response = client.get(f"/api/intermediate-checks/{check_id}")
    assert response.status_code == 404

def test_delete_check_not_found(client, test_user):
    """Test deleting non-existent check"""
    response = client.delete("/api/intermediate-checks/9999")
    assert response.status_code == 404

def test_get_equipment_check_history(client, test_user, test_equipment, db_session):
    """Test retrieving check history for equipment"""
    # Create multiple check records
    for i in range(3):
        check = IntermediateCheck(
            equipment_id=test_equipment.id,
            check_date=date.today() - timedelta(days=i*30),
            next_check_date=date.today() + timedelta(days=90-i*30),
            performed_by=test_user.id,
            functional_test_passed=True,
            accuracy_check_passed=True,
            visual_inspection_passed=True,
            overall_status="passed",
            reference_value=100.0,
            measured_value=100.0 + i*0.1,
            deviation=i*0.1,
            acceptable_range="±0.5"
        )
        db_session.add(check)
    db_session.commit()
    
    response = client.get(f"/api/intermediate-checks/equipment/{test_equipment.id}/history")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 3
    # Should be ordered by date descending (most recent first)
    assert data[0]["check_date"] >= data[1]["check_date"]

def test_partial_failure_check(client, test_user, test_equipment, check_payload):
    """Test check with some tests failing"""
    check_payload["functional_test_passed"] = True
    check_payload["accuracy_check_passed"] = False
    check_payload["visual_inspection_passed"] = True
    check_payload["overall_status"] = "failed"
    check_payload["findings"] = "Accuracy check failed - deviation exceeds limits"
    
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 201
    
    data = response.json()
    assert data["overall_status"] == "failed"
    assert data["accuracy_check_passed"] == False

def test_check_with_deviation_outside_range(client, test_user, test_equipment, check_payload):
    """Test check with measured value outside acceptable range"""
    check_payload["reference_value"] = 100.0
    check_payload["measured_value"] = 101.0
    check_payload["deviation"] = 1.0
    check_payload["acceptable_range"] = "±0.5"
    check_payload["overall_status"] = "failed"
    check_payload["findings"] = "Deviation exceeds acceptable range"
    
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 201
    
    data = response.json()
    assert data["deviation"] == 1.0
    assert data["overall_status"] == "failed"

def test_pending_status_check(client, test_user, test_equipment, check_payload):
    """Test creating check with pending status"""
    check_payload["overall_status"] = "pending"
    check_payload["findings"] = "Check in progress"
    
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 201
    
    data = response.json()
    assert data["overall_status"] == "pending"

def test_pagination(client, test_user, test_equipment, db_session):
    """Test pagination for intermediate checks list"""
    # Create 15 check records
    for i in range(15):
        check = IntermediateCheck(
            equipment_id=test_equipment.id,
            check_date=date.today() - timedelta(days=i),
            performed_by=test_user.id,
            functional_test_passed=True,
            accuracy_check_passed=True,
            visual_inspection_passed=True,
            overall_status="passed",
            reference_value=100.0,
            measured_value=100.0,
            deviation=0.0
        )
        db_session.add(check)
    db_session.commit()
    
    # Test with limit
    response = client.get("/api/intermediate-checks/?skip=0&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 10
    
    # Test skip
    response = client.get("/api/intermediate-checks/?skip=10&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5

def test_complete_check_workflow(client, test_user, test_equipment, db_session):
    """Test complete intermediate check workflow"""
    # Initial check - passed
    check_payload = {
        "equipment_id": test_equipment.id,
        "check_date": str(date.today()),
        "next_check_date": str(date.today() + timedelta(days=90)),
        "functional_test_passed": True,
        "accuracy_check_passed": True,
        "visual_inspection_passed": True,
        "overall_status": "passed",
        "reference_value": 100.0,
        "measured_value": 100.1,
        "deviation": 0.1,
        "acceptable_range": "±0.5",
        "findings": "All checks passed"
    }
    
    response = client.post("/api/intermediate-checks/", json=check_payload)
    assert response.status_code == 201
    check_id = response.json()["id"]
    
    # Equipment should be operational
    db_session.refresh(test_equipment)
    assert test_equipment.status == "operational"
    
    # Update check to failed
    update = {
        "overall_status": "failed",
        "accuracy_check_passed": False,
        "findings": "Equipment drift detected",
        "corrective_actions": "Scheduled for recalibration"
    }
    
    response = client.put(f"/api/intermediate-checks/{check_id}", json=update)
    assert response.status_code == 200
    
    # Verify update
    response = client.get(f"/api/intermediate-checks/{check_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["overall_status"] == "failed"
    assert data["corrective_actions"] == "Scheduled for recalibration"