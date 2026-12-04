import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.main import app
from app.models import User, UserRole
from app.core.security import hash_password

# Use an in-memory SQLite database with StaticPool so all connections share tables
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_test_db():
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest.fixture
def client():
    return TestClient(app)


def test_register_rider_success(client):
    payload = {
        "name": "Rahim Uddin",
        "phone": "01711223344",
        "email": "rahim@example.com",
        "password": "Password123!",
        "role": "rider",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "rahim@example.com"
    assert data["role"] == "rider"
    assert "id" in data


def test_register_duplicate_email(client):
    payload = {
        "name": "Rahim",
        "phone": "01711223344",
        "email": "duplicate@example.com",
        "password": "Password123!",
        "role": "rider",
    }
    client.post("/api/v1/auth/register", json=payload)
    # Attempt second registration with same email
    res2 = client.post("/api/v1/auth/register", json=payload)
    assert res2.status_code == 409


def test_login_and_refresh_flow(client):
    # Register
    reg_payload = {
        "name": "Karim Driver",
        "phone": "01811223344",
        "email": "karim@example.com",
        "password": "DriverPass123!",
        "role": "driver",
        "license_no": "DL-123456",
    }
    client.post("/api/v1/auth/register", json=reg_payload)

    # Login
    login_res = client.post("/api/v1/auth/login", json={"email": "karim@example.com", "password": "DriverPass123!"})
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data
    assert "refresh_token" in token_data

    # Access /api/v1/me with access token
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    me_res = client.get("/api/v1/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "karim@example.com"

    # Refresh token
    refresh_res = client.post("/api/v1/auth/refresh", json={"refresh_token": token_data["refresh_token"]})
    assert refresh_res.status_code == 200
    new_token_data = refresh_res.json()
    assert "access_token" in new_token_data
