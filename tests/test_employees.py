# tests/test_employees.py

import pytest
from datetime import date
from app.models.auth import User, Role, RoleUser, RoleType
from app.models import Employee
from app.dependencies import get_hr_user

# ---------------------------
# Mock HR user for authentication
# ---------------------------
def override_get_hr_user():
    """Mock HR user with proper role"""
    user = User(
        id=1, 
        username="hruser", 
        email="hr@example.com",
        firstName="HR",
        lastName="Manager",
        is_active=True
    )
    # Mock the roles relationship
    user.roles = []
    return user

# ---------------------------
# Fixtures
# ---------------------------
@pytest.fixture(autouse=True)
def mock_auth(client):
    """Override authentication for all employee tests"""
    from app.main import app
    app.dependency_overrides[get_hr_user] = override_get_hr_user
    yield
    app.dependency_overrides.clear()

@pytest.fixture
def test_user(db_session):
    """Create a test user in the database"""
    user = User(
        id=1,
        username="hruser",
        email="hr@example.com",
        firstName="HR",
        lastName="Manager",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def test_employee_user(db_session):
    """Create a user that will be linked to an employee"""
    user = User(
        id=2,
        username="employee1",
        email="employee1@example.com",
        firstName="John",
        lastName="Doe",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def employee_payload(test_employee_user):
    """Basic employee creation payload"""
    return {
        "employee_id": "EMP-001",
        "user_id": test_employee_user.id,
        "position": "Software Engineer",
        "department": "Engineering",
        "hire_date": str(date(2023, 1, 15)),
        "salary": 75000.00,
        "manager_id": None
    }

@pytest.fixture
def test_employee(db_session, test_employee_user):
    """Create a test employee in the database"""
    employee = Employee(
        employee_id="EMP-001",
        user_id=test_employee_user.id,
        position="Software Engineer",
        department="Engineering",
        hire_date=date(2023, 1, 15),
        salary=75000.00,
        is_active=True
    )
    db_session.add(employee)
    db_session.commit()
    db_session.refresh(employee)
    return employee

# ---------------------------
# CREATE Employee Tests
# ---------------------------
def test_create_employee(client, test_user, employee_payload):
    """Test creating a new employee"""
    response = client.post("/api/employees", json=employee_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["employee_id"] == "EMP-001"
    assert data["position"] == "Software Engineer"
    assert data["department"] == "Engineering"
    assert data["user_id"] == employee_payload["user_id"]
    assert data["is_active"] is True
    assert "id" in data
    assert "created_at" in data

def test_create_employee_duplicate_employee_id(client, test_user, test_employee, employee_payload):
    """Test creating employee with duplicate employee_id fails"""
    response = client.post("/api/employees", json=employee_payload)
    assert response.status_code == 400
    assert "Employee ID already exists" in response.json()["detail"]

def test_create_employee_nonexistent_user(client, test_user, employee_payload):
    """Test creating employee with non-existent user_id fails"""
    employee_payload["user_id"] = 99999
    response = client.post("/api/employees", json=employee_payload)
    assert response.status_code == 404
    assert "User not found" in response.json()["detail"]

def test_create_employee_with_manager(client, test_user, test_employee, db_session):
    """Test creating employee with a manager"""
    # Create second user for new employee with unique identifiers
    user2 = User(
        id=103,
        username="emp_with_mgr_unique",
        email="empwithmgr@example.com",
        firstName="Jane",
        lastName="Smith",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True
    )
    db_session.add(user2)
    db_session.commit()
    db_session.refresh(user2)
    
    new_employee_payload = {
        "employee_id": "EMP-002-MGR",
        "user_id": user2.id,
        "position": "Junior Developer",
        "department": "Engineering",
        "hire_date": str(date(2023, 6, 1)),
        "salary": 65000.00,
        "manager_id": test_employee.id
    }
    
    response = client.post("/api/employees", json=new_employee_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["manager_id"] == test_employee.id
    assert data["user_id"] == user2.id

def test_create_employee_optional_fields(client, test_user, test_employee_user):
    """Test creating employee without optional fields"""
    minimal_payload = {
        "employee_id": "EMP-003",
        "user_id": test_employee_user.id,
        "position": "Intern",
        "department": "HR",
        "hire_date": str(date.today())
    }
    response = client.post("/api/employees", json=minimal_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["salary"] is None
    assert data["manager_id"] is None

# ---------------------------
# LIST Employees Tests
# ---------------------------
def test_list_employees(client, test_user, test_employee):
    """Test listing all employees"""
    response = client.get("/api/employees")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["employee_id"] == "EMP-001"

def test_list_employees_with_pagination(client, test_user, db_session, test_employee_user):
    """Test listing employees with pagination"""
    # Create multiple employees
    for i in range(5):
        user = User(
            id=10 + i,
            username=f"emp{i}",
            email=f"emp{i}@example.com",
            firstName=f"Employee{i}",
            lastName="Test",
            password_hash="hashed",
            is_active=True
        )
        db_session.add(user)
    db_session.commit()
    
    for i in range(5):
        employee = Employee(
            employee_id=f"EMP-{100+i}",
            user_id=10 + i,
            position="Developer",
            department="Engineering",
            hire_date=date.today(),
            is_active=True
        )
        db_session.add(employee)
    db_session.commit()
    
    # Test pagination
    response = client.get("/api/employees?skip=0&limit=3")
    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 3

def test_list_employees_filter_by_department(client, test_user, db_session, test_employee):
    """Test filtering employees by department"""
    # Create employee in different department
    user = User(
        id=20,
        username="hremployee",
        email="hremp@example.com",
        firstName="HR",
        lastName="Employee",
        password_hash="hashed",
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    
    hr_employee = Employee(
        employee_id="EMP-HR-001",
        user_id=20,
        position="HR Manager",
        department="HR",
        hire_date=date.today(),
        is_active=True
    )
    db_session.add(hr_employee)
    db_session.commit()
    
    # Filter by Engineering
    response = client.get("/api/employees?department=Engineering")
    assert response.status_code == 200
    data = response.json()
    for emp in data:
        assert emp["department"] == "Engineering"
    
    # Filter by HR
    response = client.get("/api/employees?department=HR")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    for emp in data:
        assert emp["department"] == "HR"

def test_list_employees_only_active(client, test_user, db_session, test_employee):
    """Test that only active employees are listed"""
    # Create inactive employee
    user = User(
        id=21,
        username="inactive",
        email="inactive@example.com",
        firstName="Inactive",
        lastName="User",
        password_hash="hashed",
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    
    inactive_employee = Employee(
        employee_id="EMP-INACTIVE",
        user_id=21,
        position="Former Employee",
        department="Engineering",
        hire_date=date.today(),
        is_active=False
    )
    db_session.add(inactive_employee)
    db_session.commit()
    
    response = client.get("/api/employees")
    assert response.status_code == 200
    data = response.json()
    employee_ids = [emp["employee_id"] for emp in data]
    assert "EMP-INACTIVE" not in employee_ids

# ---------------------------
# GET Employee by ID Tests
# ---------------------------
def test_get_employee_by_id(client, test_user, test_employee):
    """Test getting a specific employee by ID"""
    response = client.get(f"/api/employees/{test_employee.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_employee.id
    assert data["employee_id"] == "EMP-001"
    assert data["position"] == "Software Engineer"

def test_get_employee_not_found(client, test_user):
    """Test getting non-existent employee returns 404"""
    response = client.get("/api/employees/99999")
    assert response.status_code == 404
    assert "Employee not found" in response.json()["detail"]

# ---------------------------
# UPDATE Employee Tests
# ---------------------------
def test_update_employee(client, test_user, test_employee):
    """Test updating employee information"""
    update_payload = {
        "position": "Senior Software Engineer",
        "salary": 95000.00,
        "department": "Engineering"
    }
    response = client.put(f"/api/employees/{test_employee.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["position"] == "Senior Software Engineer"
    assert data["salary"] == 95000.00
    assert data["department"] == "Engineering"

def test_update_employee_partial(client, test_user, test_employee):
    """Test partial update of employee"""
    update_payload = {
        "position": "Lead Engineer"
    }
    response = client.put(f"/api/employees/{test_employee.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["position"] == "Lead Engineer"
    # Other fields should remain unchanged
    assert data["department"] == "Engineering"
    assert data["salary"] == 75000.00

def test_update_employee_not_found(client, test_user):
    """Test updating non-existent employee returns 404"""
    update_payload = {"position": "Manager"}
    response = client.put("/api/employees/99999", json=update_payload)
    assert response.status_code == 404
    assert "Employee not found" in response.json()["detail"]

def test_update_employee_manager(client, test_user, test_employee, db_session):
    """Test updating employee's manager"""
    # Create manager
    manager_user = User(
        id=30,
        username="manager",
        email="manager@example.com",
        firstName="Manager",
        lastName="User",
        password_hash="hashed",
        is_active=True
    )
    db_session.add(manager_user)
    db_session.commit()
    
    manager = Employee(
        employee_id="EMP-MGR-001",
        user_id=30,
        position="Engineering Manager",
        department="Engineering",
        hire_date=date.today(),
        is_active=True
    )
    db_session.add(manager)
    db_session.commit()
    
    update_payload = {"manager_id": manager.id}
    response = client.put(f"/api/employees/{test_employee.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["manager_id"] == manager.id

# ---------------------------
# DEACTIVATE Employee Tests
# ---------------------------
def test_deactivate_employee(client, test_user, test_employee, db_session):
    """Test deactivating an employee"""
    response = client.delete(f"/api/employees/{test_employee.id}")
    assert response.status_code == 200
    data = response.json()
    assert "deactivated successfully" in data["message"]
    
    # Verify employee is deactivated in database
    db_session.refresh(test_employee)
    assert test_employee.is_active is False

def test_deactivate_employee_not_found(client, test_user):
    """Test deactivating non-existent employee returns 404"""
    response = client.delete("/api/employees/99999")
    assert response.status_code == 404
    assert "Employee not found" in response.json()["detail"]

def test_deactivate_already_inactive_employee(client, test_user, db_session, test_employee):
    """Test deactivating already inactive employee"""
    # First deactivation
    client.delete(f"/api/employees/{test_employee.id}")
    
    # Second deactivation should still work
    response = client.delete(f"/api/employees/{test_employee.id}")
    assert response.status_code == 200

# ---------------------------
# GET Subordinates Tests
# ---------------------------
def test_get_subordinates(client, test_user, test_employee, db_session):
    """Test getting an employee's subordinates"""
    # Create subordinates
    for i in range(3):
        user = User(
            id=40 + i,
            username=f"subordinate{i}",
            email=f"sub{i}@example.com",
            firstName=f"Subordinate{i}",
            lastName="Test",
            password_hash="hashed",
            is_active=True
        )
        db_session.add(user)
    db_session.commit()
    
    for i in range(3):
        subordinate = Employee(
            employee_id=f"EMP-SUB-{i}",
            user_id=40 + i,
            position="Junior Developer",
            department="Engineering",
            hire_date=date.today(),
            manager_id=test_employee.id,
            is_active=True
        )
        db_session.add(subordinate)
    db_session.commit()
    
    response = client.get(f"/api/employees/{test_employee.id}/subordinates")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    for subordinate in data:
        assert subordinate["manager_id"] == test_employee.id

def test_get_subordinates_no_subordinates(client, test_user, test_employee):
    """Test getting subordinates when employee has none"""
    response = client.get(f"/api/employees/{test_employee.id}/subordinates")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0

def test_get_subordinates_includes_inactive(client, test_user, test_employee, db_session):
    """Test that subordinates endpoint returns all subordinates including inactive"""
    # Create active subordinate
    user1 = User(
        id=50,
        username="activesub",
        email="activesub@example.com",
        firstName="Active",
        lastName="Sub",
        password_hash="hashed",
        is_active=True
    )
    db_session.add(user1)
    
    # Create inactive subordinate
    user2 = User(
        id=51,
        username="inactivesub",
        email="inactivesub@example.com",
        firstName="Inactive",
        lastName="Sub",
        password_hash="hashed",
        is_active=True
    )
    db_session.add(user2)
    db_session.commit()
    
    active_sub = Employee(
        employee_id="EMP-ACTIVE-SUB",
        user_id=50,
        position="Developer",
        department="Engineering",
        hire_date=date.today(),
        manager_id=test_employee.id,
        is_active=True
    )
    db_session.add(active_sub)
    
    inactive_sub = Employee(
        employee_id="EMP-INACTIVE-SUB",
        user_id=51,
        position="Developer",
        department="Engineering",
        hire_date=date.today(),
        manager_id=test_employee.id,
        is_active=False
    )
    db_session.add(inactive_sub)
    db_session.commit()
    
    response = client.get(f"/api/employees/{test_employee.id}/subordinates")
    assert response.status_code == 200
    data = response.json()
    # Should return both active and inactive subordinates
    assert len(data) == 2

# ---------------------------
# Edge Cases and Validation Tests
# ---------------------------
def test_create_employee_invalid_date_format(client, test_user, employee_payload):
    """Test creating employee with invalid date format"""
    employee_payload["hire_date"] = "invalid-date"
    response = client.post("/api/employees", json=employee_payload)
    assert response.status_code == 422  # Validation error

def test_pagination_invalid_params(client, test_user, test_employee):
    """Test pagination with invalid parameters"""
    # Negative skip
    response = client.get("/api/employees?skip=-1")
    assert response.status_code == 422
    
    # Limit too high
    response = client.get("/api/employees?limit=101")
    assert response.status_code == 422
    
    # Limit zero or negative
    response = client.get("/api/employees?limit=0")
    assert response.status_code == 422

def test_update_employee_empty_payload(client, test_user, test_employee):
    """Test updating employee with empty payload"""
    response = client.put(f"/api/employees/{test_employee.id}", json={})
    assert response.status_code == 200
    # Should return unchanged employee
    data = response.json()
    assert data["position"] == test_employee.position