# tests/test_equipment_dashboard.py

import pytest
from datetime import date, timedelta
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
    """Override authentication for all dashboard tests"""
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
def test_equipment_set(db_session, test_user):
    """Create a set of test equipment with different statuses"""
    equipment_list = []
    
    # Operational equipment
    for i in range(3):
        eq = Equipment(
            equipment_id=f"EQ-OP-{i:03d}",
            name=f"Operational Equipment {i}",
            manufacturer="Agilent",
            model="Model-A",
            serial_number=f"SN-OP-{i:03d}",
            category="Analytical",
            location="Lab 101",
            status="operational",
            is_active=True,
            created_by=test_user.id
        )
        equipment_list.append(eq)
    
    # Under maintenance
    for i in range(2):
        eq = Equipment(
            equipment_id=f"EQ-UM-{i:03d}",
            name=f"Maintenance Equipment {i}",
            manufacturer="Agilent",
            model="Model-B",
            serial_number=f"SN-UM-{i:03d}",
            category="Analytical",
            location="Lab 102",
            status="under_maintenance",
            is_active=True,
            created_by=test_user.id
        )
        equipment_list.append(eq)
    
    # Calibration due
    eq = Equipment(
        equipment_id="EQ-CD-001",
        name="Calibration Due Equipment",
        manufacturer="Agilent",
        model="Model-C",
        serial_number="SN-CD-001",
        category="Analytical",
        location="Lab 103",
        status="calibration_due",
        is_active=True,
        created_by=test_user.id
    )
    equipment_list.append(eq)
    
    # Out of service
    eq = Equipment(
        equipment_id="EQ-OS-001",
        name="Out of Service Equipment",
        manufacturer="Agilent",
        model="Model-D",
        serial_number="SN-OS-001",
        category="Analytical",
        location="Lab 104",
        status="out_of_service",
        is_active=True,
        created_by=test_user.id
    )
    equipment_list.append(eq)
    
    # Inactive equipment (should not be counted)
    eq = Equipment(
        equipment_id="EQ-IA-001",
        name="Inactive Equipment",
        manufacturer="Agilent",
        model="Model-E",
        serial_number="SN-IA-001",
        category="Analytical",
        location="Storage",
        status="operational",
        is_active=False,
        created_by=test_user.id
    )
    equipment_list.append(eq)
    
    for eq in equipment_list:
        db_session.add(eq)
    db_session.commit()
    
    for eq in equipment_list:
        db_session.refresh(eq)
    
    return equipment_list

@pytest.fixture
def equipment_with_scheduled_activities(db_session, test_user):
    """Create equipment with upcoming and overdue activities"""
    today = date.today()
    equipment_list = []
    
    # Equipment with upcoming calibration (in 10 days)
    eq1 = Equipment(
        equipment_id="EQ-CAL-001",
        name="Upcoming Calibration",
        manufacturer="Agilent",
        model="Model-1",
        serial_number="SN-CAL-001",
        category="Analytical",
        location="Lab 201",
        status="operational",
        is_active=True,
        next_calibration_date=today + timedelta(days=10),
        created_by=test_user.id
    )
    equipment_list.append(eq1)
    
    # Equipment with overdue calibration (10 days ago)
    eq2 = Equipment(
        equipment_id="EQ-CAL-002",
        name="Overdue Calibration",
        manufacturer="Agilent",
        model="Model-2",
        serial_number="SN-CAL-002",
        category="Analytical",
        location="Lab 202",
        status="calibration_due",
        is_active=True,
        next_calibration_date=today - timedelta(days=10),
        created_by=test_user.id
    )
    equipment_list.append(eq2)
    
    # Equipment with upcoming maintenance (in 15 days)
    eq3 = Equipment(
        equipment_id="EQ-MAINT-001",
        name="Upcoming Maintenance",
        manufacturer="Shimadzu",
        model="Model-3",
        serial_number="SN-MAINT-001",
        category="Analytical",
        location="Lab 203",
        status="operational",
        is_active=True,
        next_maintenance_date=today + timedelta(days=15),
        created_by=test_user.id
    )
    equipment_list.append(eq3)
    
    # Equipment with overdue maintenance (5 days ago)
    eq4 = Equipment(
        equipment_id="EQ-MAINT-002",
        name="Overdue Maintenance",
        manufacturer="Shimadzu",
        model="Model-4",
        serial_number="SN-MAINT-002",
        category="Analytical",
        location="Lab 204",
        status="operational",
        is_active=True,
        next_maintenance_date=today - timedelta(days=5),
        created_by=test_user.id
    )
    equipment_list.append(eq4)
    
    # Equipment with upcoming intermediate check (in 7 days)
    eq5 = Equipment(
        equipment_id="EQ-CHECK-001",
        name="Upcoming Check",
        manufacturer="Waters",
        model="Model-5",
        serial_number="SN-CHECK-001",
        category="Analytical",
        location="Lab 205",
        status="operational",
        is_active=True,
        next_intermediate_check_date=today + timedelta(days=7),
        created_by=test_user.id
    )
    equipment_list.append(eq5)
    
    # Equipment with overdue intermediate check (3 days ago)
    eq6 = Equipment(
        equipment_id="EQ-CHECK-002",
        name="Overdue Check",
        manufacturer="Waters",
        model="Model-6",
        serial_number="SN-CHECK-002",
        category="Analytical",
        location="Lab 206",
        status="operational",
        is_active=True,
        next_intermediate_check_date=today - timedelta(days=3),
        created_by=test_user.id
    )
    equipment_list.append(eq6)
    
    # Equipment with activity beyond 30 days (should not appear in default upcoming)
    eq7 = Equipment(
        equipment_id="EQ-FUTURE-001",
        name="Future Activity",
        manufacturer="Thermo",
        model="Model-7",
        serial_number="SN-FUTURE-001",
        category="Analytical",
        location="Lab 207",
        status="operational",
        is_active=True,
        next_calibration_date=today + timedelta(days=60),
        created_by=test_user.id
    )
    equipment_list.append(eq7)
    
    for eq in equipment_list:
        db_session.add(eq)
    db_session.commit()
    
    for eq in equipment_list:
        db_session.refresh(eq)
    
    return equipment_list

# ---------------------------
# Test Cases
# ---------------------------
def test_get_equipment_stats(client, test_user, test_equipment_set):
    """Test retrieving equipment statistics"""
    response = client.get("/api/equipment_dashboard/stats")
    assert response.status_code == 200
    
    data = response.json()
    assert data["total_equipment"] == 7  # All active equipment
    assert data["operational"] == 3
    assert data["under_maintenance"] == 2
    assert data["calibration_due"] == 1
    assert data["out_of_service"] == 1

def test_get_equipment_stats_empty_database(client, test_user):
    """Test stats with no equipment"""
    response = client.get("/api/equipment_dashboard/stats")
    assert response.status_code == 200
    
    data = response.json()
    assert data["total_equipment"] == 0
    assert data["operational"] == 0
    assert data["under_maintenance"] == 0
    assert data["calibration_due"] == 0
    assert data["out_of_service"] == 0

def test_get_equipment_stats_excludes_inactive(client, test_user, test_equipment_set):
    """Test that inactive equipment is not counted in stats"""
    response = client.get("/api/equipment_dashboard/stats")
    assert response.status_code == 200
    
    data = response.json()
    # Should be 7, not 8 (excluding the inactive one)
    assert data["total_equipment"] == 7

def test_get_upcoming_activities_default(client, test_user, equipment_with_scheduled_activities):
    """Test retrieving upcoming activities (default 30 days)"""
    response = client.get("/api/equipment_dashboard/upcoming-activities")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    # Should have 3 upcoming activities (calibration, maintenance, check) within 30 days
    assert len(data) == 3
    
    # Check activities are sorted by days_until_due
    for i in range(len(data) - 1):
        assert data[i]["days_until_due"] <= data[i + 1]["days_until_due"]
    
    # Verify activity types
    activity_types = {activity["activity_type"] for activity in data}
    assert "calibration" in activity_types
    assert "maintenance" in activity_types
    assert "intermediate_check" in activity_types

def test_get_upcoming_activities_custom_days(client, test_user, equipment_with_scheduled_activities):
    """Test retrieving upcoming activities with custom time range"""
    response = client.get("/api/equipment_dashboard/upcoming-activities?days=7")
    assert response.status_code == 200
    
    data = response.json()
    # Should only have the intermediate check (7 days)
    assert len(data) == 1
    assert data[0]["activity_type"] == "intermediate_check"
    assert data[0]["days_until_due"] == 7

def test_get_upcoming_activities_extended_range(client, test_user, equipment_with_scheduled_activities):
    """Test retrieving upcoming activities with extended time range"""
    response = client.get("/api/equipment_dashboard/upcoming-activities?days=90")
    assert response.status_code == 200
    
    data = response.json()
    # Should include the future activity (60 days out)
    assert len(data) >= 4

def test_get_upcoming_activities_structure(client, test_user, equipment_with_scheduled_activities):
    """Test structure of upcoming activities response"""
    response = client.get("/api/equipment_dashboard/upcoming-activities")
    assert response.status_code == 200
    
    data = response.json()
    if len(data) > 0:
        activity = data[0]
        assert "equipment_id" in activity
        assert "equipment_name" in activity
        assert "activity_type" in activity
        assert "due_date" in activity
        assert "days_until_due" in activity
        assert activity["days_until_due"] >= 0  # All should be future activities

def test_get_overdue_activities(client, test_user, equipment_with_scheduled_activities):
    """Test retrieving overdue activities"""
    response = client.get("/api/equipment_dashboard/overdue-activities")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    # Should have 3 overdue activities (calibration, maintenance, check)
    assert len(data) == 3
    
    # All days_until_due should be negative (overdue)
    for activity in data:
        assert activity["days_until_due"] < 0
    
    # Check activities are sorted by most overdue first (most negative)
    for i in range(len(data) - 1):
        assert data[i]["days_until_due"] <= data[i + 1]["days_until_due"]

def test_get_overdue_activities_types(client, test_user, equipment_with_scheduled_activities):
    """Test that all activity types appear in overdue"""
    response = client.get("/api/equipment_dashboard/overdue-activities")
    assert response.status_code == 200
    
    data = response.json()
    activity_types = {activity["activity_type"] for activity in data}
    assert "calibration" in activity_types
    assert "maintenance" in activity_types
    assert "intermediate_check" in activity_types

def test_get_overdue_activities_empty(client, test_user, db_session):
    """Test overdue activities with no overdue items"""
    # Create equipment with only future dates
    today = date.today()
    eq = Equipment(
        equipment_id="EQ-FUTURE-001",
        name="Future Equipment",
        manufacturer="Agilent",
        model="Model-X",
        serial_number="SN-FUTURE-001",
        category="Analytical",
        location="Lab 301",
        status="operational",
        is_active=True,
        next_calibration_date=today + timedelta(days=30),
        next_maintenance_date=today + timedelta(days=60),
        next_intermediate_check_date=today + timedelta(days=15),
        created_by=test_user.id
    )
    db_session.add(eq)
    db_session.commit()
    
    response = client.get("/api/equipment_dashboard/overdue-activities")
    assert response.status_code == 200
    
    data = response.json()
    assert len(data) == 0

def test_upcoming_activities_excludes_inactive(client, test_user, db_session):
    """Test that inactive equipment is excluded from upcoming activities"""
    today = date.today()
    
    # Active equipment with upcoming activity
    eq_active = Equipment(
        equipment_id="EQ-ACTIVE-001",
        name="Active Equipment",
        manufacturer="Agilent",
        model="Model-A",
        serial_number="SN-ACTIVE-001",
        category="Analytical",
        location="Lab 401",
        status="operational",
        is_active=True,
        next_calibration_date=today + timedelta(days=10),
        created_by=test_user.id
    )
    
    # Inactive equipment with upcoming activity (should be excluded)
    eq_inactive = Equipment(
        equipment_id="EQ-INACTIVE-001",
        name="Inactive Equipment",
        manufacturer="Agilent",
        model="Model-B",
        serial_number="SN-INACTIVE-001",
        category="Analytical",
        location="Storage",
        status="operational",
        is_active=False,
        next_calibration_date=today + timedelta(days=10),
        created_by=test_user.id
    )
    
    db_session.add(eq_active)
    db_session.add(eq_inactive)
    db_session.commit()
    
    response = client.get("/api/equipment_dashboard/upcoming-activities")
    assert response.status_code == 200
    
    data = response.json()
    # Should only include the active equipment
    assert len(data) == 1
    assert data[0]["equipment_id"] == "EQ-ACTIVE-001"

def test_overdue_activities_excludes_inactive(client, test_user, db_session):
    """Test that inactive equipment is excluded from overdue activities"""
    today = date.today()
    
    # Active equipment with overdue activity
    eq_active = Equipment(
        equipment_id="EQ-ACTIVE-002",
        name="Active Overdue",
        manufacturer="Agilent",
        model="Model-C",
        serial_number="SN-ACTIVE-002",
        category="Analytical",
        location="Lab 402",
        status="operational",
        is_active=True,
        next_calibration_date=today - timedelta(days=10),
        created_by=test_user.id
    )
    
    # Inactive equipment with overdue activity (should be excluded)
    eq_inactive = Equipment(
        equipment_id="EQ-INACTIVE-002",
        name="Inactive Overdue",
        manufacturer="Agilent",
        model="Model-D",
        serial_number="SN-INACTIVE-002",
        category="Analytical",
        location="Storage",
        status="operational",
        is_active=False,
        next_calibration_date=today - timedelta(days=10),
        created_by=test_user.id
    )
    
    db_session.add(eq_active)
    db_session.add(eq_inactive)
    db_session.commit()
    
    response = client.get("/api/equipment_dashboard/overdue-activities")
    assert response.status_code == 200
    
    data = response.json()
    # Should only include the active equipment
    assert len(data) == 1
    assert data[0]["equipment_id"] == "EQ-ACTIVE-002"

def test_activities_with_null_dates(client, test_user, db_session):
    """Test that equipment with null activity dates is excluded"""
    eq = Equipment(
        equipment_id="EQ-NULL-001",
        name="No Scheduled Activities",
        manufacturer="Agilent",
        model="Model-E",
        serial_number="SN-NULL-001",
        category="Analytical",
        location="Lab 501",
        status="operational",
        is_active=True,
        next_calibration_date=None,
        next_maintenance_date=None,
        next_intermediate_check_date=None,
        created_by=test_user.id
    )
    db_session.add(eq)
    db_session.commit()
    
    response_upcoming = client.get("/api/equipment_dashboard/upcoming-activities")
    assert response_upcoming.status_code == 200
    assert len(response_upcoming.json()) == 0
    
    response_overdue = client.get("/api/equipment_dashboard/overdue-activities")
    assert response_overdue.status_code == 200
    assert len(response_overdue.json()) == 0

def test_multiple_activities_same_equipment(client, test_user, db_session):
    """Test equipment with multiple upcoming activities"""
    today = date.today()
    
    eq = Equipment(
        equipment_id="EQ-MULTI-001",
        name="Multiple Activities",
        manufacturer="Agilent",
        model="Model-F",
        serial_number="SN-MULTI-001",
        category="Analytical",
        location="Lab 601",
        status="operational",
        is_active=True,
        next_calibration_date=today + timedelta(days=10),
        next_maintenance_date=today + timedelta(days=15),
        next_intermediate_check_date=today + timedelta(days=5),
        created_by=test_user.id
    )
    db_session.add(eq)
    db_session.commit()
    
    response = client.get("/api/equipment_dashboard/upcoming-activities")
    assert response.status_code == 200
    
    data = response.json()
    # Should have 3 activities for the same equipment
    assert len(data) == 3
    
    # All should be for the same equipment
    assert all(activity["equipment_id"] == "EQ-MULTI-001" for activity in data)
    
    # Should be sorted by days_until_due
    assert data[0]["days_until_due"] == 5  # intermediate_check
    assert data[1]["days_until_due"] == 10  # calibration
    assert data[2]["days_until_due"] == 15  # maintenance