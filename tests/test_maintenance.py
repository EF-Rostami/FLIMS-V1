# tests/test_maintenance.py

import pytest
from datetime import date, datetime, timedelta
from app.models.auth import User
from app.models.equipment import Equipment, Maintenance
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
    """Override authentication for all maintenance tests"""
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
def maintenance_payload(test_equipment):
    """Sample maintenance payload"""
    return {
        "equipment_id": test_equipment.id,
        "maintenance_type": "preventive",
        "status": "scheduled",
        "scheduled_date": str(date.today() + timedelta(days=7)),
        "next_maintenance_date": str(date.today() + timedelta(days=187)),
        "description": "Routine preventive maintenance",
        "work_performed": None,
        "parts_replaced": None,
        "cost": 250.00,
        "downtime_hours": None,
        "findings": None,
        "recommendations": None,
        "notes": "Scheduled maintenance"
    }

@pytest.fixture
def test_maintenance(db_session, test_equipment, test_user):
    """Create a test maintenance record"""
    maintenance = Maintenance(
        equipment_id=test_equipment.id,
        maintenance_type="preventive",
        status="scheduled",
        scheduled_date=date.today() + timedelta(days=7),
        next_maintenance_date=date.today() + timedelta(days=187),
        performed_by=test_user.id,
        description="Routine check",
        cost=250.00
    )
    db_session.add(maintenance)
    db_session.commit()
    db_session.refresh(maintenance)
    return maintenance

# ---------------------------
# Test Cases
# ---------------------------
def test_create_maintenance(client, test_user, test_equipment, maintenance_payload):
    """Test creating a new maintenance record"""
    response = client.post("/api/maintenances/", json=maintenance_payload)
    assert response.status_code == 201
    
    data = response.json()
    assert data["equipment_id"] == test_equipment.id
    assert data["maintenance_type"] == "preventive"
    assert data["status"] == "scheduled"
    assert data["performed_by"] == test_user.id

def test_create_maintenance_invalid_equipment(client, test_user, maintenance_payload):
    """Test creating maintenance with non-existent equipment"""
    maintenance_payload["equipment_id"] = 9999
    response = client.post("/api/maintenances/", json=maintenance_payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Equipment not found"

def test_create_maintenance_in_progress_updates_status(client, test_user, test_equipment, maintenance_payload, db_session):
    """Test that in_progress maintenance updates equipment status"""
    maintenance_payload["status"] = "in_progress"
    response = client.post("/api/maintenances/", json=maintenance_payload)
    assert response.status_code == 201
    
    # Check equipment status updated to under_maintenance
    db_session.refresh(test_equipment)
    assert test_equipment.status == "under_maintenance"

def test_create_maintenance_completed_updates_status(client, test_user, test_equipment, maintenance_payload, db_session):
    """Test that completed maintenance updates equipment status and dates"""
    maintenance_payload["status"] = "completed"
    maintenance_payload["scheduled_date"] = str(date.today())
    response = client.post("/api/maintenances/", json=maintenance_payload)
    assert response.status_code == 201
    
    # Check equipment status and dates updated
    db_session.refresh(test_equipment)
    assert test_equipment.status == "operational"
    assert test_equipment.last_maintenance_date == date.today()
    assert test_equipment.next_maintenance_date is not None

def test_get_all_maintenances(client, test_user, test_maintenance):
    """Test retrieving all maintenance records"""
    response = client.get("/api/maintenances/")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["id"] == test_maintenance.id

def test_get_maintenances_with_equipment_filter(client, test_user, test_equipment, test_maintenance):
    """Test filtering maintenances by equipment"""
    response = client.get(f"/api/maintenances/?equipment_id={test_equipment.id}")
    assert response.status_code == 200
    
    data = response.json()
    assert all(m["equipment_id"] == test_equipment.id for m in data)

def test_get_maintenances_with_status_filter(client, test_user, test_maintenance):
    """Test filtering maintenances by status"""
    response = client.get("/api/maintenances/?status_filter=scheduled")
    assert response.status_code == 200
    
    data = response.json()
    assert all(m["status"] == "scheduled" for m in data)

def test_get_maintenances_with_type_filter(client, test_user, test_maintenance):
    """Test filtering maintenances by type"""
    response = client.get("/api/maintenances/?maintenance_type=preventive")
    assert response.status_code == 200
    
    data = response.json()
    assert all(m["maintenance_type"] == "preventive" for m in data)

def test_get_maintenance_by_id(client, test_user, test_maintenance):
    """Test retrieving a specific maintenance record"""
    response = client.get(f"/api/maintenances/{test_maintenance.id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == test_maintenance.id
    assert data["maintenance_type"] == "preventive"

def test_get_maintenance_not_found(client, test_user):
    """Test retrieving non-existent maintenance record"""
    response = client.get("/api/maintenances/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Maintenance record not found"

def test_update_maintenance(client, test_user, test_maintenance):
    """Test updating a maintenance record"""
    update_payload = {
        "status": "completed",
        "work_performed": "Replaced filters, cleaned sensors",
        "parts_replaced": "Air filter, Oil filter",
        "downtime_hours": 2.5
    }
    
    response = client.put(f"/api/maintenances/{test_maintenance.id}", json=update_payload)
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "completed"
    assert data["work_performed"] == "Replaced filters, cleaned sensors"
    assert data["downtime_hours"] == 2.5

def test_update_maintenance_status_to_in_progress(client, test_user, test_equipment, test_maintenance, db_session):
    """Test updating maintenance status to in_progress updates equipment"""
    update_payload = {"status": "in_progress"}
    
    response = client.put(f"/api/maintenances/{test_maintenance.id}", json=update_payload)
    assert response.status_code == 200
    
    # Check equipment status updated
    db_session.refresh(test_equipment)
    assert test_equipment.status == "under_maintenance"

def test_update_maintenance_status_to_completed(client, test_user, test_equipment, test_maintenance, db_session):
    """Test updating maintenance status to completed updates equipment"""
    update_payload = {
        "status": "completed",
        "next_maintenance_date": str(date.today() + timedelta(days=180))
    }
    
    response = client.put(f"/api/maintenances/{test_maintenance.id}", json=update_payload)
    assert response.status_code == 200
    
    # Check equipment status updated
    db_session.refresh(test_equipment)
    assert test_equipment.status == "operational"
    assert test_equipment.next_maintenance_date == date.today() + timedelta(days=180)

def test_update_maintenance_not_found(client, test_user):
    """Test updating non-existent maintenance record"""
    update_payload = {"status": "completed"}
    response = client.put("/api/maintenances/9999", json=update_payload)
    assert response.status_code == 404

def test_delete_maintenance(client, test_user, test_maintenance):
    """Test deleting a maintenance record"""
    maintenance_id = test_maintenance.id
    
    response = client.delete(f"/api/maintenances/{maintenance_id}")
    assert response.status_code == 204
    
    # Verify deletion
    response = client.get(f"/api/maintenances/{maintenance_id}")
    assert response.status_code == 404

def test_delete_maintenance_not_found(client, test_user):
    """Test deleting non-existent maintenance record"""
    response = client.delete("/api/maintenances/9999")
    assert response.status_code == 404

def test_get_equipment_maintenance_history(client, test_user, test_equipment, db_session):
    """Test retrieving maintenance history for equipment"""
    # Create multiple maintenance records
    for i in range(3):
        maintenance = Maintenance(
            equipment_id=test_equipment.id,
            maintenance_type="preventive" if i % 2 == 0 else "corrective",
            status="completed",
            scheduled_date=date.today() - timedelta(days=i*60),
            performed_by=test_user.id,
            description=f"Maintenance {i+1}",
            cost=250.00 + i*50
        )
        db_session.add(maintenance)
    db_session.commit()
    
    response = client.get(f"/api/maintenances/equipment/{test_equipment.id}/history")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 3
    # Should be ordered by date descending (most recent first)
    assert data[0]["scheduled_date"] >= data[1]["scheduled_date"]

def test_maintenance_types(client, test_user, test_equipment, db_session):
    """Test creating different maintenance types"""
    maintenance_types = ["preventive", "corrective", "predictive"]
    
    for mtype in maintenance_types:
        maintenance = Maintenance(
            equipment_id=test_equipment.id,
            maintenance_type=mtype,
            status="scheduled",
            scheduled_date=date.today() + timedelta(days=7),
            performed_by=test_user.id,
            description=f"{mtype} maintenance"
        )
        db_session.add(maintenance)
    db_session.commit()
    
    response = client.get("/api/maintenances/")
    assert response.status_code == 200
    
    data = response.json()
    types_found = {m["maintenance_type"] for m in data}
    assert types_found == set(maintenance_types)

def test_maintenance_statuses(client, test_user, test_equipment, db_session):
    """Test different maintenance statuses"""
    statuses = ["scheduled", "in_progress", "completed", "cancelled"]
    
    for status in statuses:
        maintenance = Maintenance(
            equipment_id=test_equipment.id,
            maintenance_type="preventive",
            status=status,
            scheduled_date=date.today() + timedelta(days=7),
            performed_by=test_user.id,
            description=f"Status: {status}"
        )
        db_session.add(maintenance)
    db_session.commit()
    
    response = client.get("/api/maintenances/")
    assert response.status_code == 200
    
    data = response.json()
    statuses_found = {m["status"] for m in data}
    assert statuses_found == set(statuses)

def test_pagination(client, test_user, test_equipment, db_session):
    """Test pagination for maintenance list"""
    # Create 15 maintenance records
    for i in range(15):
        maintenance = Maintenance(
            equipment_id=test_equipment.id,
            maintenance_type="preventive",
            status="scheduled",
            scheduled_date=date.today() - timedelta(days=i),
            performed_by=test_user.id,
            description=f"Maintenance {i}"
        )
        db_session.add(maintenance)
    db_session.commit()
    
    # Test with limit
    response = client.get("/api/maintenances/?skip=0&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 10
    
    # Test skip
    response = client.get("/api/maintenances/?skip=10&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5

def test_corrective_maintenance_workflow(client, test_user, test_equipment, db_session):
    """Test complete corrective maintenance workflow"""
    # Create corrective maintenance
    payload = {
        "equipment_id": test_equipment.id,
        "maintenance_type": "corrective",
        "status": "scheduled",
        "scheduled_date": str(date.today()),
        "description": "Equipment malfunction - sensor failure"
    }
    
    response = client.post("/api/maintenances/", json=payload)
    assert response.status_code == 201
    maintenance_id = response.json()["id"]
    
    # Start maintenance
    response = client.put(f"/api/maintenances/{maintenance_id}", json={"status": "in_progress"})
    assert response.status_code == 200
    db_session.refresh(test_equipment)
    assert test_equipment.status == "under_maintenance"
    
    # Complete maintenance
    response = client.put(f"/api/maintenances/{maintenance_id}", json={
        "status": "completed",
        "work_performed": "Replaced sensor",
        "parts_replaced": "Temperature sensor",
        "cost": 500.00
    })
    assert response.status_code == 200
    db_session.refresh(test_equipment)
    assert test_equipment.status == "operational"