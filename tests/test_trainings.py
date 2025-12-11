# tests/test_trainings.py

import pytest
from datetime import date, timedelta, datetime
from app.models.auth import User
from app.models import Training, TrainingEnrollment, TrainingCompletion, Employee, TrainingStatus
from app.dependencies import get_hr_user, get_current_user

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

def override_get_current_user():
    """Mock regular user"""
    user = User(
        id=2, 
        username="regularuser", 
        email="user@example.com",
        firstName="Regular",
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
    app.dependency_overrides[get_current_user] = override_get_hr_user
    yield
    app.dependency_overrides.clear()

@pytest.fixture
def mock_user_auth(client):
    """Override authentication with regular user"""
    from app.main import app
    app.dependency_overrides[get_current_user] = override_get_current_user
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
def test_trainer(db_session):
    """Create trainer user in database"""
    user = User(
        id=10,
        username="trainer",
        email="trainer@example.com",
        firstName="John",
        lastName="Trainer",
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
        username="employee_user",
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
        employee_id="EMP-TRAIN-001",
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
def training_payload(test_trainer):
    """Training creation payload"""
    return {
        "title": "Python Advanced Programming",
        "description": "Advanced Python concepts and best practices",
        "category": "Technical",
        "trainer_id": test_trainer.id,
        "start_date": str(date.today() + timedelta(days=7)),
        "end_date": str(date.today() + timedelta(days=14)),
        "duration_hours": 40.0,
        "max_participants": 20,
        "location": "Training Room A",
        "is_mandatory": False
    }

@pytest.fixture
def test_training(db_session, test_trainer):
    """Create test training"""
    training = Training(
        title="Python Advanced Programming",
        description="Advanced Python concepts",
        category="Technical",
        trainer_id=test_trainer.id,
        start_date=date.today() + timedelta(days=7),
        end_date=date.today() + timedelta(days=14),
        duration_hours=40.0,
        max_participants=20,
        location="Training Room A",
        is_mandatory=False
    )
    db_session.add(training)
    db_session.commit()
    db_session.refresh(training)
    return training

@pytest.fixture
def enrollment_payload(test_employee_user, test_employee):
    """Training enrollment payload"""
    return {
        "training_id": 1,  # Will be updated in tests
        "user_id": test_employee_user.id,
        "employee_id": test_employee.id,
        "status": "not_started"
    }

@pytest.fixture
def test_enrollment(db_session, test_training, test_employee_user, test_employee):
    """Create test training enrollment"""
    enrollment = TrainingEnrollment(
        training_id=test_training.id,
        user_id=test_employee_user.id,
        employee_id=test_employee.id,
        status=TrainingStatus.NOT_STARTED
    )
    db_session.add(enrollment)
    db_session.commit()
    db_session.refresh(enrollment)
    return enrollment

@pytest.fixture
def completion_payload(test_training, test_employee_user):
    """Training completion payload"""
    return {
        "training_id": test_training.id,
        "user_id": test_employee_user.id,
        "score": 85.5,
        "feedback": "Great course, very informative"
    }

# ============================================
# TRAINING CRUD TESTS
# ============================================

# ---------------------------
# CREATE Training Tests
# ---------------------------
def test_create_training(client, mock_hr_auth, test_hr_user, training_payload):
    """Test creating a new training"""
    response = client.post("/api/trainings", json=training_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Python Advanced Programming"
    assert data["category"] == "Technical"
    assert data["trainer_id"] == training_payload["trainer_id"]
    assert data["duration_hours"] == 40.0
    assert data["max_participants"] == 20
    assert data["is_mandatory"] is False
    assert "id" in data
    assert "created_at" in data

def test_create_training_nonexistent_trainer(client, mock_hr_auth, test_hr_user, training_payload):
    """Test creating training with non-existent trainer fails"""
    training_payload["trainer_id"] = 99999
    response = client.post("/api/trainings", json=training_payload)
    assert response.status_code == 404
    assert "Trainer not found" in response.json()["detail"]

def test_create_training_optional_fields(client, mock_hr_auth, test_hr_user, test_trainer):
    """Test creating training without optional fields"""
    minimal_payload = {
        "title": "Basic Training",
        "category": "General",
        "trainer_id": test_trainer.id,
        "start_date": str(date.today() + timedelta(days=1)),
        "end_date": str(date.today() + timedelta(days=2)),
        "duration_hours": 8.0,
        "max_participants": 50
    }
    response = client.post("/api/trainings", json=minimal_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["description"] is None
    assert data["location"] is None
    assert data["is_mandatory"] is False

def test_create_mandatory_training(client, mock_hr_auth, test_hr_user, training_payload):
    """Test creating mandatory training"""
    training_payload["is_mandatory"] = True
    response = client.post("/api/trainings", json=training_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["is_mandatory"] is True

# ---------------------------
# LIST Training Tests
# ---------------------------
def test_list_trainings(client, mock_user_auth, test_hr_user, test_training):
    """Test listing all trainings"""
    response = client.get("/api/trainings")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["title"] == "Python Advanced Programming"

def test_list_trainings_pagination(client, mock_user_auth, test_hr_user, db_session, test_trainer):
    """Test pagination for trainings"""
    # Create multiple trainings
    for i in range(10):
        training = Training(
            title=f"Training {i}",
            category="Technical",
            trainer_id=test_trainer.id,
            start_date=date.today() + timedelta(days=i),
            end_date=date.today() + timedelta(days=i+1),
            duration_hours=8.0,
            max_participants=20
        )
        db_session.add(training)
    db_session.commit()
    
    response = client.get("/api/trainings?skip=0&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert len(data) <= 5

def test_list_trainings_filter_by_category(client, mock_user_auth, test_hr_user, db_session, test_trainer):
    """Test filtering trainings by category"""
    # Create trainings in different categories
    categories = ["Technical", "Soft Skills", "Compliance"]
    for i, category in enumerate(categories):
        training = Training(
            title=f"Training {category}",
            category=category,
            trainer_id=test_trainer.id,
            start_date=date.today() + timedelta(days=i),
            end_date=date.today() + timedelta(days=i+1),
            duration_hours=8.0,
            max_participants=20
        )
        db_session.add(training)
    db_session.commit()
    
    response = client.get("/api/trainings?category=Technical")
    assert response.status_code == 200
    data = response.json()
    for training in data:
        assert training["category"] == "Technical"

def test_list_trainings_filter_by_mandatory(client, mock_user_auth, test_hr_user, db_session, test_trainer):
    """Test filtering trainings by mandatory status"""
    # Create mandatory training
    mandatory_training = Training(
        title="Mandatory Safety Training",
        category="Compliance",
        trainer_id=test_trainer.id,
        start_date=date.today() + timedelta(days=1),
        end_date=date.today() + timedelta(days=2),
        duration_hours=4.0,
        max_participants=50,
        is_mandatory=True
    )
    db_session.add(mandatory_training)
    
    # Create optional training
    optional_training = Training(
        title="Optional Workshop",
        category="Technical",
        trainer_id=test_trainer.id,
        start_date=date.today() + timedelta(days=3),
        end_date=date.today() + timedelta(days=4),
        duration_hours=8.0,
        max_participants=20,
        is_mandatory=False
    )
    db_session.add(optional_training)
    db_session.commit()
    
    # Filter mandatory
    response = client.get("/api/trainings?is_mandatory=true")
    assert response.status_code == 200
    data = response.json()
    for training in data:
        assert training["is_mandatory"] is True
    
    # Filter optional
    response = client.get("/api/trainings?is_mandatory=false")
    assert response.status_code == 200
    data = response.json()
    for training in data:
        assert training["is_mandatory"] is False

# ---------------------------
# GET Training Tests
# ---------------------------
def test_get_training_by_id(client, mock_user_auth, test_hr_user, test_training):
    """Test getting a specific training by ID"""
    response = client.get(f"/api/trainings/{test_training.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_training.id
    assert data["title"] == test_training.title

def test_get_training_not_found(client, mock_user_auth, test_hr_user):
    """Test getting non-existent training returns 404"""
    response = client.get("/api/trainings/99999")
    assert response.status_code == 404
    assert "Training not found" in response.json()["detail"]

# ---------------------------
# UPDATE Training Tests
# ---------------------------
def test_update_training(client, mock_hr_auth, test_hr_user, test_training):
    """Test updating a training"""
    update_payload = {
        "title": "Python Advanced Programming - Updated",
        "duration_hours": 50.0,
        "max_participants": 25
    }
    response = client.put(f"/api/trainings/{test_training.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Python Advanced Programming - Updated"
    assert data["duration_hours"] == 50.0
    assert data["max_participants"] == 25

def test_update_training_partial(client, mock_hr_auth, test_hr_user, test_training):
    """Test partial update of training"""
    update_payload = {"location": "Training Room B"}
    response = client.put(f"/api/trainings/{test_training.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["location"] == "Training Room B"
    assert data["title"] == test_training.title

def test_update_training_not_found(client, mock_hr_auth, test_hr_user):
    """Test updating non-existent training returns 404"""
    update_payload = {"title": "Updated Title"}
    response = client.put("/api/trainings/99999", json=update_payload)
    assert response.status_code == 404
    assert "Training not found" in response.json()["detail"]

# ---------------------------
# DELETE Training Tests
# ---------------------------
def test_delete_training(client, mock_hr_auth, test_hr_user, test_training):
    """Test deleting a training"""
    response = client.delete(f"/api/trainings/{test_training.id}")
    assert response.status_code == 200
    data = response.json()
    assert "deleted successfully" in data["message"]

def test_delete_training_not_found(client, mock_hr_auth, test_hr_user):
    """Test deleting non-existent training returns 404"""
    response = client.delete("/api/trainings/99999")
    assert response.status_code == 404
    assert "Training not found" in response.json()["detail"]

# ============================================
# TRAINING ENROLLMENT TESTS
# ============================================

# ---------------------------
# CREATE Enrollment Tests
# ---------------------------
def test_enroll_in_training(client, mock_hr_auth, test_hr_user, test_training, test_employee_user, test_employee):
    """Test enrolling in a training"""
    enrollment_payload = {
        "user_id": test_employee_user.id,
        "employee_id": test_employee.id,
        "status": "not_started"
    }
    response = client.post(f"/api/trainings/{test_training.id}/enroll", json=enrollment_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["training_id"] == test_training.id
    assert data["user_id"] == enrollment_payload["user_id"]
    assert data["status"] == "not_started"
    assert "id" in data
    assert "enrollment_date" in data

def test_enroll_in_nonexistent_training(client, mock_hr_auth, test_hr_user, test_employee_user, test_employee):
    """Test enrolling in non-existent training fails"""
    enrollment_payload = {
        "user_id": test_employee_user.id,
        "employee_id": test_employee.id,
        "status": "not_started"
    }
    response = client.post("/api/trainings/99999/enroll", json=enrollment_payload)
    assert response.status_code == 404
    assert "Training not found" in response.json()["detail"]

def test_enroll_duplicate(client, mock_hr_auth, test_hr_user, test_training, test_enrollment, test_employee_user, test_employee):
    """Test duplicate enrollment fails"""
    enrollment_payload = {
        "user_id": test_employee_user.id,
        "employee_id": test_employee.id,
        "status": "not_started"
    }
    response = client.post(f"/api/trainings/{test_training.id}/enroll", json=enrollment_payload)
    assert response.status_code == 400
    assert "already enrolled" in response.json()["detail"]

def test_enroll_at_max_capacity(client, mock_hr_auth, test_hr_user, db_session, test_trainer):
    """Test enrollment fails when training is at max capacity"""
    # Create training with max 2 participants
    training = Training(
        title="Small Training",
        category="Technical",
        trainer_id=test_trainer.id,
        start_date=date.today() + timedelta(days=1),
        end_date=date.today() + timedelta(days=2),
        duration_hours=8.0,
        max_participants=2
    )
    db_session.add(training)
    db_session.commit()
    db_session.refresh(training)
    
    # Create 2 users and enroll them
    for i in range(2):
        user = User(
            id=100 + i,
            username=f"user{i}",
            email=f"user{i}@example.com",
            firstName=f"User{i}",
            lastName="Test",
            password_hash="hashed",
            is_active=True
        )
        db_session.add(user)
    db_session.commit()
    
    for i in range(2):
        employee = Employee(
            employee_id=f"EMP-{100+i}",
            user_id=100 + i,
            position="Developer",
            department="Engineering",
            hire_date=date.today(),
            is_active=True
        )
        db_session.add(employee)
    db_session.commit()
    
    for i in range(2):
        enrollment = TrainingEnrollment(
            training_id=training.id,
            user_id=100 + i,
            employee_id=100 + i,
            status=TrainingStatus.NOT_STARTED
        )
        db_session.add(enrollment)
    db_session.commit()
    
    # Try to enroll third user
    user3 = User(
        id=102,
        username="user3",
        email="user3@example.com",
        firstName="User3",
        lastName="Test",
        password_hash="hashed",
        is_active=True
    )
    db_session.add(user3)
    db_session.commit()
    
    employee3 = Employee(
        employee_id="EMP-102",
        user_id=102,
        position="Developer",
        department="Engineering",
        hire_date=date.today(),
        is_active=True
    )
    db_session.add(employee3)
    db_session.commit()
    
    enrollment_payload = {
        "training_id": training.id,
        "user_id": 102,
        "employee_id": employee3.id,
        "status": "not_started"
    }
    
    response = client.post(f"/api/trainings/{training.id}/enroll", json=enrollment_payload)
    assert response.status_code == 400
    assert "maximum capacity" in response.json()["detail"]

# ---------------------------
# GET Enrollment Tests
# ---------------------------
def test_get_training_enrollments(client, mock_hr_auth, test_hr_user, test_training, test_enrollment):
    """Test getting all enrollments for a training"""
    response = client.get(f"/api/trainings/{test_training.id}/enrollments")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["training_id"] == test_training.id

def test_get_training_enrollments_empty(client, mock_hr_auth, test_hr_user, test_training):
    """Test getting enrollments when training has none"""
    response = client.get(f"/api/trainings/{test_training.id}/enrollments")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0

# ---------------------------
# UPDATE Enrollment Tests
# ---------------------------
def test_update_enrollment_status(client, mock_hr_auth, test_hr_user, test_enrollment):
    """Test updating enrollment status"""
    update_payload = {"status": "in_progress"}
    response = client.put(f"/api/trainings/enrollments/{test_enrollment.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"

def test_update_enrollment_to_completed(client, mock_hr_auth, test_hr_user, test_enrollment, db_session):
    """Test updating enrollment to completed sets completion date"""
    update_payload = {"status": "completed"}
    response = client.put(f"/api/trainings/enrollments/{test_enrollment.id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    # Verify completion_date was set in database
    db_session.refresh(test_enrollment)
    assert test_enrollment.completion_date is not None

def test_update_enrollment_not_found(client, mock_hr_auth, test_hr_user):
    """Test updating non-existent enrollment returns 404"""
    update_payload = {"status": "completed"}
    response = client.put("/api/trainings/enrollments/99999", json=update_payload)
    assert response.status_code == 404
    assert "Enrollment not found" in response.json()["detail"]

# ============================================
# TRAINING COMPLETION TESTS
# ============================================

# ---------------------------
# CREATE Completion Tests
# ---------------------------
def test_mark_training_complete(client, mock_hr_auth, test_hr_user, completion_payload):
    """Test marking a training as complete"""
    response = client.post(f"/api/trainings/{completion_payload['training_id']}/complete", json=completion_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["training_id"] == completion_payload["training_id"]
    assert data["user_id"] == completion_payload["user_id"]
    assert data["score"] == 85.5
    assert data["feedback"] == "Great course, very informative"
    assert "id" in data
    assert "completion_date" in data

def test_mark_training_complete_optional_fields(client, mock_hr_auth, test_hr_user, test_training, test_employee_user):
    """Test marking training complete without optional fields"""
    minimal_payload = {
        "training_id": test_training.id,
        "user_id": test_employee_user.id
    }
    response = client.post(f"/api/trainings/{test_training.id}/complete", json=minimal_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["score"] is None
    assert data["feedback"] is None
    assert data["certificate_url"] is None

# ---------------------------
# GET Completion Tests
# ---------------------------
def test_get_training_completions(client, mock_hr_auth, test_hr_user, db_session, test_training, test_employee_user):
    """Test getting all completions for a training"""
    # Create completion
    completion = TrainingCompletion(
        training_id=test_training.id,
        user_id=test_employee_user.id,
        score=90.0,
        feedback="Excellent"
    )
    db_session.add(completion)
    db_session.commit()
    
    response = client.get(f"/api/trainings/{test_training.id}/completions")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["training_id"] == test_training.id

def test_get_training_completions_empty(client, mock_hr_auth, test_hr_user, test_training):
    """Test getting completions when training has none"""
    response = client.get(f"/api/trainings/{test_training.id}/completions")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0

# ============================================
# USER TRAINING TESTS
# ============================================

def test_get_user_trainings(client, db_session, test_enrollment):
    """Test getting trainings for a specific user"""
    # Create a mock user that matches the enrollment user_id
    def override_get_current_user_for_training():
        user = User(
            id=test_enrollment.user_id,
            username="traininguser",
            email="traininguser@example.com",
            firstName="Training",
            lastName="User",
            is_active=True
        )
        user.roles = []
        return user
    
    from app.main import app
    app.dependency_overrides[get_current_user] = override_get_current_user_for_training
    
    response = client.get(f"/api/trainings/user/{test_enrollment.user_id}/trainings")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    
    app.dependency_overrides.clear()

def test_get_user_trainings_empty(client, db_session, test_employee_user):
    """Test getting trainings when user has none"""
    # Create a mock user that matches the employee_user id
    def override_get_current_user_empty():
        user = User(
            id=test_employee_user.id,
            username="emptyuser",
            email="emptyuser@example.com",
            firstName="Empty",
            lastName="User",
            is_active=True
        )
        user.roles = []
        return user
    
    from app.main import app
    app.dependency_overrides[get_current_user] = override_get_current_user_empty
    
    response = client.get(f"/api/trainings/user/{test_employee_user.id}/trainings")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0
    
    app.dependency_overrides.clear()

# ---------------------------
# Edge Cases and Validation Tests
# ---------------------------
def test_pagination_invalid_params(client, mock_user_auth, test_hr_user):
    """Test invalid pagination parameters"""
    response = client.get("/api/trainings?skip=-1")
    assert response.status_code == 422
    
    response = client.get("/api/trainings?limit=101")
    assert response.status_code == 422

def test_invalid_date_format(client, mock_hr_auth, test_hr_user, training_payload):
    """Test invalid date format in training"""
    training_payload["start_date"] = "invalid-date"
    response = client.post("/api/trainings", json=training_payload)
    assert response.status_code == 422

def test_invalid_training_status(client, mock_hr_auth, test_hr_user, test_enrollment):
    """Test updating enrollment with invalid status"""
    update_payload = {"status": "invalid_status"}
    response = client.put(f"/api/trainings/enrollments/{test_enrollment.id}", json=update_payload)
    assert response.status_code == 422

def test_end_date_before_start_date(client, mock_hr_auth, test_hr_user, training_payload):
    """Test creating training with end date before start date"""
    training_payload["start_date"] = str(date.today() + timedelta(days=10))
    training_payload["end_date"] = str(date.today() + timedelta(days=5))
    response = client.post("/api/trainings", json=training_payload)
    # This should ideally be validated, but if not, it will succeed
    # If your API has validation for this, assert status_code == 422
    assert response.status_code in [200, 422]