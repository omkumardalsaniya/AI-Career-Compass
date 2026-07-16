import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Create in-memory SQLite database for testing in isolation.
# StaticPool is CRITICAL here: it forces all SQLAlchemy connections to share
# the same underlying sqlite3 connection. Without it, each connection opens a
# fresh, empty in-memory database and the tables created by the fixture are
# invisible to connections opened inside the TestClient request handlers.
TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # <-- ensures all connections share same in-memory DB
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db():
    """
    Creates and tears down the test database around each test function.
    Uses in-memory SQLite for maximum speed and isolation.
    """
    # Import Base AND all models so SQLAlchemy registers them with Base.metadata
    # before create_all is called. Without this, Base.metadata is empty.
    from app.database import Base
    from app.models import models  # noqa: F401 — side-effect: registers all ORM models
    # Now create all tables on the isolated test engine
    Base.metadata.create_all(bind=test_engine)
    db_session = TestingSessionLocal()
    try:
        yield db_session
    finally:
        db_session.close()
        # Drop all tables — guarantees clean state for the next test
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db):
    """
    Provides a FastAPI TestClient that uses the test database session.
    Overrides the get_db dependency for the duration of each test.
    """
    from app.main import app
    from app.database import get_db

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
