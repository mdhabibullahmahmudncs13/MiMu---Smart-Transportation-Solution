import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.main import app
from app.models import User, DriverProfile, Vehicle, UserRole, VerificationStatus, VehicleStatus
from app.core.security import hash_password, create_token

TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


def test_vehicle_registration_and_driver_online_toggle(client):
    db = TestingSessionLocal()

    # Create Driver
    driver = User(
        name="Selim Driver",
        phone="01511223344",
        email="selim@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.DRIVER,
    )
    db.add(driver)
    db.flush()

    driver_profile = DriverProfile(
        user_id=driver.id,
        license_no="LIC-SELIM-1",
        status=VerificationStatus.PENDING,
        is_online=False,
    )
    db.add(driver_profile)
    db.commit()

    driver_token = create_token({"sub": str(driver.id), "role": "driver"})

    # 1. Register a vehicle
    veh_res = client.post(
        "/api/v1/vehicles",
        headers={"Authorization": f"Bearer {driver_token}"},
        json={"type": "bike", "plate_no": "DHA-BA-1234"},
    )
    assert veh_res.status_code == 201
    veh_data = veh_res.json()
    assert veh_data["plate_no"] == "DHA-BA-1234"
    assert veh_data["status"] == "pending"

    # 2. Duplicate plate registration fails
    dup_res = client.post(
        "/api/v1/vehicles",
        headers={"Authorization": f"Bearer {driver_token}"},
        json={"type": "bike", "plate_no": "dha-ba-1234"},
    )
    assert dup_res.status_code == 409

    # 3. Driver cannot toggle online while status is PENDING
    online_fail = client.post(
        "/api/v1/me/driver/toggle-online",
        headers={"Authorization": f"Bearer {driver_token}"},
    )
    assert online_fail.status_code == 403

    # 4. Promote driver to APPROVED
    driver_profile.status = VerificationStatus.APPROVED
    db.add(driver_profile)
    db.commit()

    # 5. Driver can now toggle online
    online_ok = client.post(
        "/api/v1/me/driver/toggle-online",
        headers={"Authorization": f"Bearer {driver_token}"},
    )
    assert online_ok.status_code == 200
    assert online_ok.json()["is_online"] is True

    # 6. Driver updates location
    loc_res = client.post(
        "/api/v1/me/driver/location",
        headers={"Authorization": f"Bearer {driver_token}"},
        json={"lat": 23.8103, "lng": 90.4125},
    )
    assert loc_res.status_code == 200
    assert loc_res.json()["last_lat"] == 23.8103
    assert loc_res.json()["last_lng"] == 90.4125
