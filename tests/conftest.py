import pytest
import sys
import os
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.db.session import Base
from app.api.deps import get_db
from app.core.security import create_access_token

# Test database URL (in-memory SQLite for fast tests)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

# Create test engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def override_get_db(db_session):
    """Override database dependency."""
    def _override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = _override_get_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def client(override_get_db):
    """Create an async test client."""
    import asyncio
    from fastapi.testclient import TestClient
    
    # Use TestClient for simplicity
    return TestClient(app)


@pytest.fixture
def test_user():
    """Create a test user data."""
    return {
        "email": "test@example.com",
        "password": "testpass123"
    }


@pytest.fixture
def auth_headers(test_user, db_session):
    """Create authentication headers for test user."""
    from app.crud.user import create_user
    from app.schemas.user import UserCreate
    
    # Create the user in the test database
    user_create = UserCreate(email=test_user["email"], password=test_user["password"])
    create_user(db_session, user_create)
    db_session.commit()
    
    # Create token for the user
    access_token = create_access_token(data={"sub": test_user["email"]})
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def sample_task():
    """Create a sample task data."""
    return {
        "title": "Test Task",
        "description": "This is a test task"
    }
