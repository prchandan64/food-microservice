import os
import sys
import uuid
import pytest
from datetime import datetime, timezone, timedelta
from typing import Generator

# Ensure food service app is on python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from jose import jwt

# Ensure test environment settings
os.environ["ENVIRONMENT"] = "test"
os.environ["SECRET_KEY"] = "dev_insecure_super_secret_jwt_key_change_in_production_2026"

from app.core.config import settings
from app.db.session import Base, get_db
from app.db.seed import seed_food_database_if_empty
from app.main import app

# Always use isolated in-memory SQLite or designated isolated test database to protect persistent databases
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "sqlite:///:memory:")

# Strict Safety Guard: Never allow destructive test fixtures to point to a production database
if "food_db" in TEST_DATABASE_URL and "test" not in TEST_DATABASE_URL:
    raise RuntimeError(
        f"CRITICAL SAFETY GUARD: Refusing to run tests against suspected production database: {TEST_DATABASE_URL}. "
        "Test database URL must contain 'test' or use in-memory SQLite."
    )

connect_args = {}
if TEST_DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

test_engine = create_engine(TEST_DATABASE_URL, connect_args=connect_args)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    seed_food_database_if_empty(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def db() -> Generator[Session, None, None]:
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def student_token() -> str:
    payload = {
        "sub": "11111111-1111-4111-a111-111111111111",
        "email": "alex.chen@university.edu",
        "full_name": "Alex Chen",
        "role": "STUDENT",
        "student_reference": "STD-2026-001",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        "iss": "campus-platform",
        "aud": "transportation-service",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


@pytest.fixture
def student_maya_token() -> str:
    payload = {
        "sub": "22222222-2222-4222-a222-222222222222",
        "email": "maya.patel@university.edu",
        "full_name": "Maya Patel",
        "role": "STUDENT",
        "student_reference": "STD-2026-002",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        "iss": "campus-platform",
        "aud": "food-service",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


@pytest.fixture
def admin_token() -> str:
    payload = {
        "sub": "88888888-8888-4888-a888-888888888888",
        "email": "sarah.jenkins@university.edu",
        "full_name": "Sarah Jenkins",
        "role": "ADMIN",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        "iss": "campus-platform",
        "aud": "campus-platform",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


@pytest.fixture
def vendor_token() -> str:
    payload = {
        "sub": "77777777-7777-4777-a777-777777777777",
        "email": "chef.rajesh@campus.internal",
        "full_name": "Chef Rajesh Sharma",
        "role": "VENDOR",
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        "iss": "campus-platform",
        "aud": "food-service",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
