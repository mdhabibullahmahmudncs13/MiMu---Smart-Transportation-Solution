import pytest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.main import app
from app.models import (
    User,
    Ride,
    Notification,
    UserRole,
    RideStatus,
    VehicleType,
)
from app.core.security import hash_password, create_token
from app.services.notification_service import create_in_app_notification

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


def test_rating_submission_and_in_app_notification(client):
    db = TestingSessionLocal()

    rider = User(
        name="Rider Rating",
        phone="01788112233",
        email="riderrate@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.RIDER,
    )
    driver = User(
        name="Driver Rating",
        phone="01888112233",
        email="driverrate@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.DRIVER,
    )
    db.add_all([rider, driver])
    db.flush()

    ride = Ride(
        rider_id=rider.id,
        driver_id=driver.id,
        vehicle_type=VehicleType.BIKE,
        pickup_lat=Decimal("23.8103"),
        pickup_lng=Decimal("90.4125"),
        dest_lat=Decimal("23.7461"),
        dest_lng=Decimal("90.3760"),
        status=RideStatus.COMPLETED,
    )
    db.add(ride)
    db.commit()

    rider_token = create_token({"sub": str(rider.id), "role": "rider"})

    # 1. Rider rates driver 5 stars
    rate_res = client.post(
        "/api/v1/ratings",
        headers={"Authorization": f"Bearer {rider_token}"},
        json={
            "ride_id": ride.id,
            "score": 5,
            "comment": "Very polite driver and smooth ride!",
        },
    )
    assert rate_res.status_code == 201
    rate_data = rate_res.json()
    assert rate_data["from_user"] == rider.id
    assert rate_data["to_user"] == driver.id
    assert rate_data["score"] == 5

    # 2. Duplicate rating is rejected
    dup_res = client.post(
        "/api/v1/ratings",
        headers={"Authorization": f"Bearer {rider_token}"},
        json={"ride_id": ride.id, "score": 4},
    )
    assert dup_res.status_code == 409

    # 3. In-app notification creation & read status
    create_in_app_notification(db, user_id=rider.id, title="Trip Completed", body="Hope you enjoyed your ride!")

    notif_res = client.get(
        "/api/v1/notifications",
        headers={"Authorization": f"Bearer {rider_token}"},
    )
    assert notif_res.status_code == 200
    notifs = notif_res.json()
    assert len(notifs) >= 1
    assert notifs[0]["is_read"] is False
    notif_id = notifs[0]["id"]

    # Mark as read
    read_res = client.put(
        f"/api/v1/notifications/{notif_id}/read",
        headers={"Authorization": f"Bearer {rider_token}"},
    )
    assert read_res.status_code == 200
    assert read_res.json()["is_read"] is True
