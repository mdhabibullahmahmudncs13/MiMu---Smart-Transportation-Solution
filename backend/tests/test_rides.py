import pytest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.main import app
from app.models import (
    User,
    DriverProfile,
    Vehicle,
    Ride,
    UserRole,
    VerificationStatus,
    VehicleStatus,
    VehicleType,
    RideStatus,
)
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


def test_complete_ride_flow(client):
    db = TestingSessionLocal()

    # 1. Setup Rider
    rider = User(
        name="Rider One",
        phone="01700112233",
        email="rider1@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.RIDER,
    )
    db.add(rider)

    # 2. Setup Online Approved Driver with Approved Bike
    driver = User(
        name="Driver One",
        phone="01800112233",
        email="driver1@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.DRIVER,
    )
    db.add(driver)
    db.flush()

    driver_profile = DriverProfile(
        user_id=driver.id,
        license_no="LIC-RIDE-1",
        status=VerificationStatus.APPROVED,
        is_online=True,
        last_lat=Decimal("23.8105"),
        last_lng=Decimal("90.4120"),
    )
    db.add(driver_profile)

    bike = Vehicle(
        owner_id=driver.id,
        type=VehicleType.BIKE,
        plate_no="DHA-HA-5555",
        status=VehicleStatus.APPROVED,
    )
    db.add(bike)
    db.commit()

    rider_token = create_token({"sub": str(rider.id), "role": "rider"})
    driver_token = create_token({"sub": str(driver.id), "role": "driver"})

    # Step A: Rider requests ride
    req_payload = {
        "vehicle_type": "bike",
        "pickup_lat": 23.8103,
        "pickup_lng": 90.4125,
        "pickup_label": "Mirpur 10",
        "dest_lat": 23.7461,
        "dest_lng": 90.3760,
        "dest_label": "Dhanmondi 27",
    }
    create_res = client.post(
        "/api/v1/rides",
        headers={"Authorization": f"Bearer {rider_token}"},
        json=req_payload,
    )
    assert create_res.status_code == 201
    ride_data = create_res.json()
    ride_id = ride_data["id"]
    assert ride_data["status"] == "requested"
    assert ride_data["driver_id"] == driver.id  # Matched nearest driver

    # Step B: Driver accepts ride
    accept_res = client.post(
        f"/api/v1/rides/{ride_id}/accept",
        headers={"Authorization": f"Bearer {driver_token}"},
    )
    assert accept_res.status_code == 200
    assert accept_res.json()["status"] == "accepted"

    # Step C: Driver starts ride
    start_res = client.post(
        f"/api/v1/rides/{ride_id}/start",
        headers={"Authorization": f"Bearer {driver_token}"},
    )
    assert start_res.status_code == 200
    assert start_res.json()["status"] == "in_progress"

    # Step D: Driver posts location update (simulating 3-5s tracking loop)
    loc_res = client.post(
        f"/api/v1/rides/{ride_id}/location",
        headers={"Authorization": f"Bearer {driver_token}"},
        json={"lat": 23.8050, "lng": 90.4050},
    )
    assert loc_res.status_code == 200
    assert loc_res.json()["recorded"] is True

    # Step E: Rider polls ride status & checks driver location
    poll_res = client.get(
        f"/api/v1/rides/{ride_id}",
        headers={"Authorization": f"Bearer {rider_token}"},
    )
    assert poll_res.status_code == 200
    poll_data = poll_res.json()
    assert poll_data["status"] == "in_progress"
    assert poll_data["last_location"]["lat"] == 23.8050

    # Step F: Driver completes ride
    complete_res = client.post(
        f"/api/v1/rides/{ride_id}/complete",
        headers={"Authorization": f"Bearer {driver_token}"},
    )
    assert complete_res.status_code == 200
    complete_data = complete_res.json()
    assert complete_data["status"] == "completed"
    assert complete_data["fare"] is not None
    assert complete_data["fare"] > 0
