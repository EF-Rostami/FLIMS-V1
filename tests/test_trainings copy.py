import pytest
from datetime import date, timedelta, datetime
from sqlalchemy.orm import Session

# IMPORTANT: Ensure your imports correctly point to your models
from app.models import Training, TrainingEnrollment, User, TrainingStatus, Role, RoleUser, RoleType, Employee
from app.dependencies import get_hr_user, get_current_user
from app.main import app 

# --- User IDs and Role Type Mapping ---
MOCK_HR_USER_ID = 10
MOCK_EMPLOYEE_USER_ID = 20
MOCK_TRAINER_USER_ID = 40
MOCK_OTHER_EMPLOYEE_USER_ID = 30


# ====================================================
# I. FIXTURES
# ====================================================

# ----------------------------------------------------
# Role Fixtures
# ----------------------------------------------------

@pytest.fixture(scope="function") # FIX 1: Changed scope to function to prevent DB wipe conflict
def roles_data(db_session: Session):
    """Ensure all required RoleType entries exist in the DB and return them in a dictionary."""
    roles_dict = {}
    for role_name in RoleType:
        role = db_session.query(Role).filter(Role.name == role_name).first()
        if not role:
            role = Role(name=role_name, description=f"The {role_name.value} role.")
            db_session.add(role)
        roles_dict[role.name] = role
    db_session.commit()
    return roles_dict

@pytest.fixture
def hr_role(roles_data):
    """Returns the HR role object."""
    return roles_data[RoleType.HR]

# ----------------------------------------------------
# User & Employee Fixtures (Creates User and linked Employee)
# ----------------------------------------------------

def _create_user_and_employee(db_session: Session, user_id: int, email: str, role_obj: Role, position: str) -> tuple[User, Employee]:
    """Helper function to create a User, link them to a Role, and create a linked Employee record."""
    user = User(
        id=user_id,
        username=f"user_{user_id}",
        email=email,
        firstName="Test",
        lastName="User",
        password_hash="hashed_password",
        is_active=True
    )
    db_session.add(user)
    db_session.flush()

    role_user = RoleUser(user_id=user.id, role_id=role_obj.id)
    db_session.add(role_user)
    
    employee = Employee(
        user_id=user.id,
        employee_id=f"EMP-{user.id}",
        position=position,
        department="Test Department",
        hire_date=date.today()
    )
    db_session.add(employee)

    db_session.commit()
    db_session.refresh(user)
    db_session.refresh(employee)
    
    return user, employee

@pytest.fixture
def hr_user(db_session, hr_role):
    """Creates HR user and returns the User object."""
    user, _ = _create_user_and_employee(db_session, MOCK_HR_USER_ID, "hr@example.com", hr_role, "HR Manager")
    return user

@pytest.fixture
def employee_user(db_session, roles_data):
    """Creates a base employee user and returns the User object."""
    employee_role = roles_data[RoleType.VIEWER] 
    user, _ = _create_user_and_employee(db_session, MOCK_EMPLOYEE_USER_ID, "employee@example.com", employee_role, "Technician")
    return user

@pytest.fixture
def trainer_user(db_session, roles_data):
    """Creates a trainer user and returns the User object."""
    trainer_role = roles_data[RoleType.TECHNICIAN] 
    user, _ = _create_user_and_employee(db_session, MOCK_TRAINER_USER_ID, "trainer@example.com", trainer_role, "Trainer")
    return user

@pytest.fixture
def other_employee_user(db_session, roles_data):
    """Creates a second employee user and returns the User object."""
    viewer_role = roles_data[RoleType.VIEWER]
    user, _ = _create_user_and_employee(db_session, MOCK_OTHER_EMPLOYEE_USER_ID, "other@example.com", viewer_role, "Assembler")
    return user

@pytest.fixture
def other_employee_employee_record(db_session, other_employee_user):
    """Helper to get the Employee record for the other_employee_user."""
    return db_session.query(Employee).filter(Employee.user_id == other_employee_user.id).first()


# ----------------------------------------------------
# Data Fixtures
# ----------------------------------------------------

@pytest.fixture
def training_payload(trainer_user):
    """Returns a valid payload for creating a training, using full datetime string (FIX 3)."""
    return {
        "title": "Security Awareness",
        "description": "Annual mandatory security training.",
        "trainer_id": trainer_user.id,
        "category": "Compliance",
        "is_mandatory": True,
        "max_participants": 5,
        "start_date": (datetime.now() + timedelta(days=1)).isoformat(), 
        "end_date": (datetime.now() + timedelta(days=2)).isoformat(),
        "duration_hours": 2.5
    }

@pytest.fixture
def enrolled_training(db_session, hr_user, trainer_user):
    """Creates a Training and enrolls the HR user, using correct status (FIX 2)."""
    training = Training(
        title="Leadership Skills",
        description="Optional course for managers.",
        trainer_id=trainer_user.id,
        category="Soft Skills",
        is_mandatory=False,
        max_participants=5,
        start_date=date.today() + timedelta(days=10),
        end_date=date.today() + timedelta(days=12),
        duration_hours=10.0
    )
    db_session.add(training)
    db_session.flush()

    # Get the linked Employee record for the HR User
    hr_employee = db_session.query(Employee).filter(Employee.user_id == hr_user.id).first()

    # Enroll HR user using the correct NOT_STARTED status
    enrollment = TrainingEnrollment(
        training_id=training.id,
        user_id=hr_user.id,
        employee_id=hr_employee.id,
        status=TrainingStatus.NOT_STARTED 
    )
    db_session.add(enrollment)
    db_session.commit()
    db_session.refresh(enrollment)
    
    return training

# ----------------------------------------------------
# Authentication Overrides
# ----------------------------------------------------

@pytest.fixture(autouse=True)
def mock_training_auth(hr_user, employee_user):
    """Sets default dependency overrides for authentication."""
    
    # NOTE: This assumes app/dependencies.py has been fixed to check user.roles

    def override_get_hr_user():
        return hr_user

    def override_get_current_user_hr():
        return hr_user

    def override_get_current_user_employee():
        return employee_user

    app.dependency_overrides[get_hr_user] = override_get_hr_user
    app.dependency_overrides[get_current_user] = override_get_current_user_hr

    yield
    app.dependency_overrides.clear()


# ====================================================
# II. TRAINING ENDPOINTS TESTS
# ====================================================

## Test Create Training

def test_create_training_success(client, training_payload, trainer_user):
    response = client.post("/api/trainings", json=training_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Security Awareness"
    assert data["trainer_id"] == trainer_user.id

def test_create_training_trainer_not_found(client, training_payload):
    training_payload["trainer_id"] = 9999 
    response = client.post("/api/trainings", json=training_payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Trainer not found"

## Test Listing Trainings

def test_list_trainings_success(client, enrolled_training):
    response = client.get("/api/trainings")
    assert response.status_code == 200
    data = response.json()
    assert any(t["title"] == "Leadership Skills" for t in data)

def test_list_trainings_with_filters(client, enrolled_training, db_session, trainer_user):
    # Create an IT mandatory training
    it_training = Training(
        title="Python Dev",
        description="...",
        trainer_id=trainer_user.id,
        category="IT",
        is_mandatory=True,
        max_participants=5,
        start_date=date.today() + timedelta(days=1),
        end_date=date.today() + timedelta(days=2),
        duration_hours=1.0
    )
    db_session.add(it_training)
    db_session.commit()

    # Filter by category
    response_cat = client.get("/api/trainings", params={"category": "IT"})
    assert response_cat.status_code == 200
    assert len(response_cat.json()) == 1
    
    # Filter by is_mandatory
    response_mand = client.get("/api/trainings", params={"is_mandatory": False})
    assert response_mand.status_code == 200
    assert any(t["title"] == "Leadership Skills" for t in response_mand.json())

## Test Get Single Training

def test_get_training_by_id_success(client, enrolled_training):
    response = client.get(f"/api/trainings/{enrolled_training.id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Leadership Skills"

def test_get_training_by_id_not_found(client):
    response = client.get("/api/trainings/99999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Training not found"

## Test Delete Training

def test_delete_training_success(client, db_session, enrolled_training):
    training_id = enrolled_training.id
    response = client.delete(f"/api/trainings/{training_id}")
    assert response.status_code == 200
    
    # Verify deletion in DB
    deleted_training = db_session.query(Training).filter(Training.id == training_id).first()
    assert deleted_training is None


# ====================================================
# III. ENROLLMENT ENDPOINTS TESTS
# ====================================================

@pytest.fixture
def capacity_training(db_session, trainer_user, employee_user):
    """Training with max_participants=1 and one existing enrollment."""
    training = Training(
        title="Full Capacity Test",
        description="...",
        trainer_id=trainer_user.id,
        category="Test",
        is_mandatory=False,
        max_participants=1,
        start_date=date.today(),
        end_date=date.today(),
        duration_hours=1.0
    )
    db_session.add(training)
    db_session.flush()
    
    # Get employee's Employee record
    emp_record = db_session.query(Employee).filter(Employee.user_id == employee_user.id).first()

    # Enroll one user to fill capacity
    enrollment = TrainingEnrollment(
        training_id=training.id,
        user_id=employee_user.id,
        employee_id=emp_record.id,
        status=TrainingStatus.NOT_STARTED
    )
    db_session.add(enrollment)
    db_session.commit()
    db_session.refresh(training)
    return training

def test_enroll_in_training_success(client, enrolled_training, other_employee_user, other_employee_employee_record):
    # FIX 4: Include employee_id in the payload
    enrollment_data = {
        "user_id": other_employee_user.id, 
        "employee_id": other_employee_employee_record.id
    }
    
    response = client.post(f"/api/trainings/{enrolled_training.id}/enroll", json=enrollment_data)
    
    assert response.status_code == 200
    assert response.json()["user_id"] == other_employee_user.id

def test_enroll_in_training_already_enrolled(client, enrolled_training, hr_user):
    # Get HR user's employee record
    hr_employee_record = client.get_db().query(Employee).filter(Employee.user_id == hr_user.id).first()
    
    # HR user is already enrolled by the fixture
    enrollment_data = {
        "user_id": hr_user.id,
        "employee_id": hr_employee_record.id
    } 
    
    response = client.post(f"/api/trainings/{enrolled_training.id}/enroll", json=enrollment_data)
    
    assert response.status_code == 400
    assert response.json()["detail"] == "User already enrolled in this training"

def test_enroll_in_training_full_capacity(client, capacity_training, other_employee_user, other_employee_employee_record):
    enrollment_data = {
        "user_id": other_employee_user.id,
        "employee_id": other_employee_employee_record.id
    }
    
    response = client.post(f"/api/trainings/{capacity_training.id}/enroll", json=enrollment_data)
    
    assert response.status_code == 400
    assert response.json()["detail"] == "Training is at maximum capacity"

def test_get_training_enrollments(client, enrolled_training):
    response = client.get(f"/api/trainings/{enrolled_training.id}/enrollments")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1

def test_update_enrollment_status_to_completed(client, db_session, enrolled_training, hr_user):
    enrollment = db_session.query(TrainingEnrollment).filter(
        (TrainingEnrollment.training_id == enrolled_training.id) &
        (TrainingEnrollment.user_id == hr_user.id)
    ).first()
    
    update_data = {"status": TrainingStatus.COMPLETED.value}
    response = client.put(f"/api/trainings/enrollments/{enrollment.id}", json=update_data)
    
    assert response.status_code == 200
    assert response.json()["status"] == TrainingStatus.COMPLETED.value
    
    updated_enrollment = db_session.query(TrainingEnrollment).filter(TrainingEnrollment.id == enrollment.id).first()
    assert updated_enrollment.status == TrainingStatus.COMPLETED

# ====================================================
# IV. USER TRAINING ENDPOINTS TESTS
# ====================================================

def test_get_user_trainings_self(client, db_session, employee_user, trainer_user):
    # Override auth to be the employee user
    def override_get_current_user_for_test(): return employee_user
    app.dependency_overrides[get_current_user] = override_get_current_user_for_test

    # Get employee's Employee record
    emp_record = db_session.query(Employee).filter(Employee.user_id == employee_user.id).first()

    # Create and enroll in a specific training for the employee
    training = Training(title="Emp Training", description="...", trainer_id=trainer_user.id, category="IT", is_mandatory=True, max_participants=10, start_date=date.today(), end_date=date.today(), duration_hours=1.0)
    db_session.add(training)
    db_session.flush()
    enrollment = TrainingEnrollment(training_id=training.id, user_id=employee_user.id, employee_id=emp_record.id, status=TrainingStatus.NOT_STARTED)
    db_session.add(enrollment)
    db_session.commit()

    response = client.get(f"/api/trainings/user/{employee_user.id}/trainings")
    
    assert response.status_code == 200
    assert len(response.json()) >= 1

def test_get_user_trainings_forbidden(client, employee_user, other_employee_user):
    # Override auth to be the first employee user (who is VIEWER)
    def override_get_current_user_for_test(): return employee_user
    app.dependency_overrides[get_current_user] = override_get_current_user_for_test

    # Employee user tries to view another employee's trainings
    response = client.get(f"/api/trainings/user/{other_employee_user.id}/trainings")
    
    assert response.status_code == 403
    assert response.json()["detail"] == "Not authorized"

def test_get_user_trainings_hr_access(client, hr_user, employee_user):
    # Override auth to be the HR user
    def override_get_current_user_for_test(): return hr_user
    app.dependency_overrides[get_current_user] = override_get_current_user_for_test
    
    # HR user views employee's trainings
    response = client.get(f"/api/trainings/user/{employee_user.id}/trainings")
    
    assert response.status_code == 200