import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db

TEST_DB_URL = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def client():
    # StaticPool ensures all connections share the same in-memory database
    engine = create_engine(
        TEST_DB_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest.fixture
def agent(client):
    resp = client.post("/agents", json={"name": "Test Agent", "email": "agent@test.com", "color": "#6366f1"})
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture
def ticket(client):
    resp = client.post("/tickets", json={
        "subject": "Test ticket subject",
        "body": "This is a test customer message about a problem.",
        "customer_name": "Test Customer",
        "customer_email": "customer@test.com",
        "priority": "medium",
    })
    assert resp.status_code == 201
    return resp.json()
