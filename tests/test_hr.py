# tests/test_hr.py

import pytest
from datetime import date, timedelta
from app.models.auth import User
from app.models import Employee, PerformanceReview, Attendance
from app.dependencies import get_hr_user, get_manager_user

# ---------------------------
# Mock users for authentication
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
    user.roles = []
    return user

def override_get_manager_user():
    """Mock manager user with proper role"""
    user = User(
        id=1, 
        username="manager", 
        email="manager@example.com",
        firstName="Manager",
        lastName="User",
        is_active=True
    )
    user.roles = []
    return user

# ---------------------------
# Fixtures
# ---------------------------
@pytest.fixture
def mock_hr_auth(client):
    """Override authentication with HR user"""
    from app.main import app
    app.dependency_overrides[get_hr_user] = override_get_hr_user
    yield
    app.dependency_overrides.clear()

@pytest.fixture
def mock_manager_auth(client):
    """Override authentication with Manager user"""
    from app.main import app
    app.dependency_overrides[get_manager_user] = override_get_manager_user
    yield
    app.dependency_overrides.clear()

@pytest.fixture
def test_hr_user(db_session):
    """Create HR user in database"""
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
def test_reviewer(db_session):
    """Create reviewer user in database"""
    user = User(
        id=10,
        username="reviewer",
        email="reviewer@example.com",
        firstName="John",
        lastName="Reviewer",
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
    """Create employee user in database"""
    user = User(
        id=20,
        username="employee_test",
        email="employee@example.com",
        firstName="Jane",
        lastName="Employee",
        password_hash="hashed_password",
        is_active=True,
        is_verified=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def test_employee(db_session, test_employee_user):
    """Create test employee"""
    employee = Employee(
        employee_id="EMP-TEST-001",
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

@pytest.fixture
def performance_review_payload(test_employee, test_reviewer):
    """Performance review creation payload"""
    return {
        "employee_id": test_employee.id,
        "reviewer_id": test_reviewer.id,
        "rating": 4.5,
        "comments": "Excellent performance this quarter",
        "review_date": str(date.today()),
        "next_review_date": str(date.today() + timedelta(days=90))
    }

@pytest.fixture
def test_performance_review(db_session, test_employee, test_reviewer):
    """Create test performance review"""
    review = PerformanceReview(
        employee_id=test_employee.id,
        reviewer_id=test_reviewer.id,
        rating=4.5,
        comments="Excellent performance",
        review_date=date.today(),
        next_review_date=date.today() + timedelta(days=90)
    )
    db_session.add(review)
    db_session.commit()
    db_session.refresh(review)
    return review

@pytest.fixture
def attendance_payload(test_employee):
    """Attendance creation payload"""
    return {
        "employee_id": test_employee.id,
        "attendance_date": str(date.today()),
        "status": "present",
        "hours_worked": 8.0,
        "notes": "On time"
    }

@pytest.fixture
def test_attendance(db_session, test_employee):
    """Create test attendance record"""
    attendance = Attendance(
        employee_id=test_employee.id,
        attendance_date=date.today(),
        status="present",
        hours_worked=8.0,
        notes="On time"
    )
    db_session.add(attendance)
    db_session.commit()
    db_session.refresh(attendance)
    return attendance

# ============================================
# PERFORMANCE REVIEW TESTS
# ============================================

# ---------------------------
# CREATE Performance Review Tests
# ---------------------------
def test_create_performance_review(client, mock_manager_auth, test_hr_user, performance_review_payload):
    """Test creating a performance review"""
    response = client.post("/api/performance-reviews", json=performance_review_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["employee_id"] == performance_review_payload["employee_id"]
    assert data["reviewer_id"] == performance_review_payload["reviewer_id"]
    assert data["rating"] == 4.5
    assert data["comments"] == "Excellent performance this quarter"
    assert "id" in data
    assert "created_at" in data

def test_create_performance_review_nonexistent_employee(client, mock_manager_auth, test_hr_user, performance_review_payload):
    """Test creating review for non-existent employee fails"""
    performance_review_payload["employee_id"] = 99999
    response = client.post("/api/performance-reviews", json=performance_review_payload)
    assert response.status_code == 404
    assert "Employee not found" in response.json()["detail"]

def test_create_performance_review_nonexistent_reviewer(client, mock_manager_auth, test_hr_user, performance_review_payload):
    """Test creating review with non-existent reviewer fails"""
    performance_review_payload["reviewer_id"] = 99999
    response = client.post("/api/performance-reviews", json=performance_review_payload)
    assert response.status_code == 404
    assert "Reviewer not found" in response.json()["detail"]

def test_create_performance_review_optional_fields(client, mock_manager_auth, test_hr_user, test_employee, test_reviewer):
    """Test creating review without optional fields"""
    minimal_payload = {
        "employee_id": test_employee.id,
        "reviewer_id": test_reviewer.id,
        "rating": 3.5,
        "review_date": str(date.today())
    }
    response = client.post("/api/performance-reviews", json=minimal_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["comments"] is None
    assert data["next_review_date"] is None

# ---------------------------
# GET Performance Review Tests
# ---------------------------
def test_get_employee_reviews(client, mock_manager_auth, test_hr_user, test_performance_review):
    """Test getting all reviews for an employee"""
    response = client.get(f"/api/performance-reviews/employee/{test_performance_review.employee_id}")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["employee_id"] == test_performance_review.employee_id

def test_get_employee_reviews_pagination(client, mock_manager_auth, test_hr_user, db_session, test_employee, test_reviewer):
    """Test pagination for employee reviews"""
    # Create multiple reviews
    for i in range(5):
        review = PerformanceReview(
            employee_id=test_employee.id,
            reviewer_id=test_reviewer.id,
            rating=4.0 + (i * 0.1),
            review_date=date.today() - timedelta(days=i*30),
            comments=f"Review {i}"
        )
        db_session.add(review)
    db_session.commit()
    
    response = client.get(f"/api/performance-reviews/employee/{test_employee.id}?skip=0&limit=3")
    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 3

def test_get_employee_reviews_no_reviews(client, mock_manager_auth, test_hr_user, test_employee):
    """Test getting reviews when employee has none"""
    response = client.get(f"/api/performance-reviews/employee/{test_employee.id}")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0

def test_get_performance_review_by_id(client, mock_manager_auth, test_hr_user, test_performance_review):
    """Test getting a specific review by ID"""
    response = client.get(f"/api/performance-reviews/{test_performance_review.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_performance_review.id
    assert data["rating"] == test_performance_review.rating

def test_get_performance_review_not_found(client, mock_manager_auth, test_hr_user):
    """Test getting non-existent review returns 404"""
    response = client.get("/api/performance-reviews/99999")
    assert response.status_code == 404
    assert "Review not found" in response.json()["detail"]

# ---------------------------
# UPDATE Performance Review Tests
# ---------------------------
def test_update_performance_review(client, mock_manager_auth, test_hr_user, test_performance_review):
    """Test updating a performance review"""
    update_payload = {
        "rating": 5.0,
        "comments": "Outstanding performance"
    }
    response = client.put(f"/api/performance-reviews/{test_performance_review.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["rating"] == 5.0
    assert data["comments"] == "Outstanding performance"

def test_update_performance_review_partial(client, mock_manager_auth, test_hr_user, test_performance_review):
    """Test partial update of review"""
    update_payload = {"rating": 4.8}
    response = client.put(f"/api/performance-reviews/{test_performance_review.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["rating"] == 4.8
    assert data["comments"] == test_performance_review.comments

def test_update_performance_review_not_found(client, mock_manager_auth, test_hr_user):
    """Test updating non-existent review returns 404"""
    update_payload = {"rating": 5.0}
    response = client.put("/api/performance-reviews/99999", json=update_payload)
    assert response.status_code == 404
    assert "Review not found" in response.json()["detail"]

# ---------------------------
# DELETE Performance Review Tests
# ---------------------------
def test_delete_performance_review(client, mock_hr_auth, test_hr_user, test_performance_review):
    """Test deleting a performance review"""
    response = client.delete(f"/api/performance-reviews/{test_performance_review.id}")
    assert response.status_code == 200
    data = response.json()
    assert "deleted successfully" in data["message"]

def test_delete_performance_review_not_found(client, mock_hr_auth, test_hr_user):
    """Test deleting non-existent review returns 404"""
    response = client.delete("/api/performance-reviews/99999")
    assert response.status_code == 404
    assert "Review not found" in response.json()["detail"]

# ============================================
# ATTENDANCE TESTS
# ============================================

# ---------------------------
# CREATE Attendance Tests
# ---------------------------
def test_record_attendance(client, mock_hr_auth, test_hr_user, attendance_payload):
    """Test recording attendance"""
    response = client.post("/api/attendance", json=attendance_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["employee_id"] == attendance_payload["employee_id"]
    assert data["status"] == "present"
    assert data["hours_worked"] == 8.0
    assert "id" in data
    assert "created_at" in data

def test_record_attendance_nonexistent_employee(client, mock_hr_auth, test_hr_user, attendance_payload):
    """Test recording attendance for non-existent employee fails"""
    attendance_payload["employee_id"] = 99999
    response = client.post("/api/attendance", json=attendance_payload)
    assert response.status_code == 404
    assert "Employee not found" in response.json()["detail"]

def test_record_attendance_duplicate_date(client, mock_hr_auth, test_hr_user, test_attendance, attendance_payload):
    """Test recording attendance twice for same date fails"""
    response = client.post("/api/attendance", json=attendance_payload)
    assert response.status_code == 400
    assert "already recorded" in response.json()["detail"]

def test_record_attendance_different_statuses(client, mock_hr_auth, test_hr_user, db_session, test_employee):
    """Test recording attendance with different statuses"""
    statuses = ["present", "absent", "late", "half_day"]
    
    for i, status in enumerate(statuses):
        payload = {
            "employee_id": test_employee.id,
            "attendance_date": str(date.today() - timedelta(days=i+1)),
            "status": status,
            "hours_worked": 8.0 if status == "present" else 4.0
        }
        response = client.post("/api/attendance", json=payload)
        assert response.status_code == 200
        assert response.json()["status"] == status

def test_record_attendance_optional_fields(client, mock_hr_auth, test_hr_user, test_employee):
    """Test recording attendance without optional fields"""
    minimal_payload = {
        "employee_id": test_employee.id,
        "attendance_date": str(date.today() - timedelta(days=10)),
        "status": "present"
    }
    response = client.post("/api/attendance", json=minimal_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["hours_worked"] is None
    assert data["notes"] is None

# ---------------------------
# GET Attendance Tests
# ---------------------------
def test_get_employee_attendance(client, mock_hr_auth, test_hr_user, test_attendance):
    """Test getting employee attendance records"""
    response = client.get(f"/api/attendance/employee/{test_attendance.employee_id}")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["employee_id"] == test_attendance.employee_id

def test_get_employee_attendance_pagination(client, mock_hr_auth, test_hr_user, db_session, test_employee):
    """Test pagination for attendance records"""
    # Create multiple attendance records
    for i in range(10):
        attendance = Attendance(
            employee_id=test_employee.id,
            attendance_date=date.today() - timedelta(days=i+1),
            status="present",
            hours_worked=8.0
        )
        db_session.add(attendance)
    db_session.commit()
    
    response = client.get(f"/api/attendance/employee/{test_employee.id}?skip=0&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 5

def test_get_employee_attendance_date_filter(client, mock_hr_auth, test_hr_user, db_session, test_employee):
    """Test filtering attendance by date range"""
    # Create attendance records over multiple days
    for i in range(30):
        attendance = Attendance(
            employee_id=test_employee.id,
            attendance_date=date.today() - timedelta(days=i),
            status="present",
            hours_worked=8.0
        )
        db_session.add(attendance)
    db_session.commit()
    
    from_date = date.today() - timedelta(days=7)
    to_date = date.today()
    
    response = client.get(
        f"/api/attendance/employee/{test_employee.id}?from_date={from_date}&to_date={to_date}"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 8  # 7 days + today

def test_get_employee_attendance_no_records(client, mock_hr_auth, test_hr_user, test_employee):
    """Test getting attendance when employee has no records"""
    response = client.get(f"/api/attendance/employee/{test_employee.id}")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0

def test_get_attendance_by_id(client, mock_hr_auth, test_hr_user, test_attendance):
    """Test getting a specific attendance record by ID"""
    response = client.get(f"/api/attendance/{test_attendance.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_attendance.id
    assert data["status"] == test_attendance.status

def test_get_attendance_not_found(client, mock_hr_auth, test_hr_user):
    """Test getting non-existent attendance returns 404"""
    response = client.get("/api/attendance/99999")
    assert response.status_code == 404
    assert "Attendance record not found" in response.json()["detail"]

# ---------------------------
# UPDATE Attendance Tests
# ---------------------------
def test_update_attendance(client, mock_hr_auth, test_hr_user, test_attendance):
    """Test updating an attendance record"""
    update_payload = {
        "status": "late",
        "hours_worked": 7.5,
        "notes": "Arrived 30 minutes late"
    }
    response = client.put(f"/api/attendance/{test_attendance.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "late"
    assert data["hours_worked"] == 7.5
    assert data["notes"] == "Arrived 30 minutes late"

def test_update_attendance_partial(client, mock_hr_auth, test_hr_user, test_attendance):
    """Test partial update of attendance"""
    update_payload = {"status": "half_day"}
    response = client.put(f"/api/attendance/{test_attendance.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "half_day"
    assert data["hours_worked"] == test_attendance.hours_worked

def test_update_attendance_not_found(client, mock_hr_auth, test_hr_user):
    """Test updating non-existent attendance returns 404"""
    update_payload = {"status": "absent"}
    response = client.put("/api/attendance/99999", json=update_payload)
    assert response.status_code == 404
    assert "Attendance record not found" in response.json()["detail"]

# ---------------------------
# DELETE Attendance Tests
# ---------------------------
def test_delete_attendance(client, mock_hr_auth, test_hr_user, test_attendance):
    """Test deleting an attendance record"""
    response = client.delete(f"/api/attendance/{test_attendance.id}")
    assert response.status_code == 200
    data = response.json()
    assert "deleted successfully" in data["message"]

def test_delete_attendance_not_found(client, mock_hr_auth, test_hr_user):
    """Test deleting non-existent attendance returns 404"""
    response = client.delete("/api/attendance/99999")
    assert response.status_code == 404
    assert "Attendance record not found" in response.json()["detail"]

# ---------------------------
# Attendance Summary Report Tests
# ---------------------------
def test_get_attendance_summary_all(client, mock_hr_auth, test_hr_user, db_session, test_employee):
    """Test getting attendance summary for all records"""
    # Create various attendance records
    statuses = ["present", "present", "absent", "late", "half_day"]
    for i, status in enumerate(statuses):
        attendance = Attendance(
            employee_id=test_employee.id,
            attendance_date=date.today() - timedelta(days=i),
            status=status,
            hours_worked=8.0 if status == "present" else 4.0
        )
        db_session.add(attendance)
    db_session.commit()
    
    response = client.get("/api/attendance/report/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_records"] == 5
    assert data["present"] == 2
    assert data["absent"] == 1
    assert data["late"] == 1
    assert data["half_day"] == 1

def test_get_attendance_summary_by_employee(client, mock_hr_auth, test_hr_user, db_session, test_employee):
    """Test getting attendance summary for specific employee"""
    # Create attendance for test employee
    for i in range(3):
        attendance = Attendance(
            employee_id=test_employee.id,
            attendance_date=date.today() - timedelta(days=i),
            status="present",
            hours_worked=8.0
        )
        db_session.add(attendance)
    db_session.commit()
    
    response = client.get(f"/api/attendance/report/summary?employee_id={test_employee.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["total_records"] >= 3
    assert data["present"] >= 3

def test_get_attendance_summary_date_range(client, mock_hr_auth, test_hr_user, db_session, test_employee):
    """Test getting attendance summary for date range"""
    # Create attendance over 30 days
    for i in range(30):
        attendance = Attendance(
            employee_id=test_employee.id,
            attendance_date=date.today() - timedelta(days=i),
            status="present" if i % 5 != 0 else "absent",
            hours_worked=8.0
        )
        db_session.add(attendance)
    db_session.commit()
    
    from_date = date.today() - timedelta(days=7)
    to_date = date.today()
    
    response = client.get(
        f"/api/attendance/report/summary?from_date={from_date}&to_date={to_date}"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_records"] <= 8

def test_get_attendance_summary_empty(client, mock_hr_auth, test_hr_user):
    """Test getting attendance summary with no records"""
    response = client.get("/api/attendance/report/summary?employee_id=99999")
    assert response.status_code == 200
    data = response.json()
    assert data["total_records"] == 0
    assert data["present"] == 0
    assert data["absent"] == 0

# ---------------------------
# Edge Cases and Validation Tests
# ---------------------------
def test_pagination_invalid_params_reviews(client, mock_manager_auth, test_hr_user, test_employee):
    """Test invalid pagination parameters for reviews"""
    response = client.get(f"/api/performance-reviews/employee/{test_employee.id}?skip=-1")
    assert response.status_code == 422
    
    response = client.get(f"/api/performance-reviews/employee/{test_employee.id}?limit=101")
    assert response.status_code == 422

def test_pagination_invalid_params_attendance(client, mock_hr_auth, test_hr_user, test_employee):
    """Test invalid pagination parameters for attendance"""
    response = client.get(f"/api/attendance/employee/{test_employee.id}?skip=-1")
    assert response.status_code == 422
    
    response = client.get(f"/api/attendance/employee/{test_employee.id}?limit=400")
    assert response.status_code == 422

def test_invalid_date_format(client, mock_hr_auth, test_hr_user, attendance_payload):
    """Test invalid date format in attendance"""
    attendance_payload["attendance_date"] = "invalid-date"
    response = client.post("/api/attendance", json=attendance_payload)
    assert response.status_code == 422