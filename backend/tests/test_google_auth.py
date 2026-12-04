import pytest
from unittest.mock import patch, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.models import DriverProfile, User, UserRole
from app.core.security import hash_password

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


def _mock_google_response(status_code=200, payload=None):
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    mock_resp.json.return_value = payload or {}
    return mock_resp


def test_google_auth_creates_new_users_without_phone_collision(client):
    """Two distinct Google users without phone numbers can both sign up."""
    with patch("httpx.get") as mock_get:
        mock_get.return_value = _mock_google_response(
            200,
            {
                "aud": settings.GOOGLE_CLIENT_ID,
                "sub": "google-sub-1",
                "email": "alice@example.com",
                "email_verified": "true",
                "name": "Alice",
                "picture": "https://example.com/alice.png",
            },
        )
        res1 = client.post("/api/v1/auth/google", json={"id_token": "tok-1", "role": "rider"})
        assert res1.status_code == 200
        d1 = res1.json()
        assert d1["is_new_user"] is True
        assert d1["user"]["email"] == "alice@example.com"
        assert d1["user"]["phone"] is None
        assert "access_token" in d1

        mock_get.return_value = _mock_google_response(
            200,
            {
                "aud": settings.GOOGLE_CLIENT_ID,
                "sub": "google-sub-2",
                "email": "bob@example.com",
                "email_verified": "true",
                "name": "Bob",
            },
        )
        res2 = client.post("/api/v1/auth/google", json={"id_token": "tok-2", "role": "business"})
        assert res2.status_code == 200
        d2 = res2.json()
        assert d2["is_new_user"] is True
        assert d2["user"]["role"] == "business"


def test_google_auth_links_existing_email_user(client):
    """Existing email/password user gets linked on first Google Sign-In."""
    db = TestingSessionLocal()
    existing = User(
        name="Existing User",
        phone="01700000001",
        email="existing@example.com",
        password_hash=hash_password("Secret123!"),
        role=UserRole.OWNER,
        is_active=True,
    )
    db.add(existing)
    db.commit()
    db.close()

    with patch("httpx.get") as mock_get:
        mock_get.return_value = _mock_google_response(
            200,
            {
                "aud": settings.GOOGLE_CLIENT_ID,
                "sub": "google-sub-existing",
                "email": "existing@example.com",
                "email_verified": "true",
                "name": "Existing User",
                "picture": "https://example.com/pic.png",
            },
        )
        res = client.post("/api/v1/auth/google", json={"id_token": "tok-existing"})
        assert res.status_code == 200
        data = res.json()
        assert data["is_new_user"] is False
        assert data["user"]["role"] == "owner"
        assert data["user"]["avatar_url"] == "https://example.com/pic.png"


def test_google_auth_rejects_invalid_and_unverified_tokens(client):
    with patch("httpx.get") as mock_get:
        mock_get.return_value = _mock_google_response(400, {"error_description": "Invalid Value"})
        res_invalid = client.post("/api/v1/auth/google", json={"id_token": "bad"})
        assert res_invalid.status_code == 401

        mock_get.return_value = _mock_google_response(
            200,
            {
                "aud": settings.GOOGLE_CLIENT_ID,
                "sub": "g-unverified",
                "email": "u@example.com",
                "email_verified": "false",
            },
        )
        res_unverified = client.post("/api/v1/auth/google", json={"id_token": "unverified"})
        assert res_unverified.status_code == 403


def test_google_auth_blocks_admin_self_registration(client):
    with patch("httpx.get") as mock_get:
        mock_get.return_value = _mock_google_response(
            200,
            {
                "aud": settings.GOOGLE_CLIENT_ID,
                "sub": "g-admin",
                "email": "admin@example.com",
                "email_verified": "true",
            },
        )
        res = client.post("/api/v1/auth/google", json={"id_token": "tok", "role": "admin"})
        assert res.status_code == 403


def test_google_auth_driver_creates_driver_profile(client):
    with patch("httpx.get") as mock_get:
        mock_get.return_value = _mock_google_response(
            200,
            {
                "sub": "g-driver-1",
                "email": "gdriver@example.com",
                "email_verified": True,
                "name": "Google Driver",
            },
        )
        res = client.post("/api/v1/auth/google", json={"access_token": "acc-tok", "role": "driver"})
        assert res.status_code == 200
        data = res.json()
        assert data["is_new_user"] is True
        assert data["user"]["role"] == "driver"

        status_res = client.get(
            "/api/v1/me/driver/status",
            headers={"Authorization": f"Bearer {data['access_token']}"},
        )
        assert status_res.status_code == 200
        assert status_res.json()["status"] == "pending"
