import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db


# -------------------------------------------------------------------
# TEST DATABASE (SQLite in-memory recommended)
# -------------------------------------------------------------------
TEST_DATABASE_URL = "sqlite:///./test.db"  
# or better: sqlite:///:memory:


engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# -------------------------------------------------------------------
# FIXTURES
# -------------------------------------------------------------------
@pytest.fixture(scope="function")
def db_session():
    """
    Creates a fresh DB for each test.
    """
    # Drop and recreate tables for each test
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client(db_session):
    """
    TestClient that uses the db_session fixture with cookie persistence.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    # ✅ Add base_url and follow_redirects for proper cookie handling
    with TestClient(app, base_url="http://testserver", follow_redirects=True) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()