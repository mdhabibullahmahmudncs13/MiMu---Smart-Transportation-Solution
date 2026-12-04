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
    Ride,
    Payment,
    Rating,
    UserRole,
    RideStatus,
    PaymentStatus,
    PaymentType,
    VehicleType,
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


def test_admin_reports_and_booking_audits(client):
    db = TestingSessionLocal()

    admin = User(
        name="Admin User",
        phone="01799000001",
        email="adminaudit@mimu.com",
        password_hash=hash_password("AdminPass123!"),
        role=UserRole.ADMIN,
    )
    rider = User(
        name="Rider Audit",
        phone="01799000002",
        email="rideraudit@mimu.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.RIDER,
    )
    driver = User(
        name="Driver Audit",
        phone="01799000003",
        email="driveraudit@mimu.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.DRIVER,
    )
    db.add_all([admin, rider, driver])
    db.flush()

    dp = DriverProfile(
        user_id=driver.id,
        license_no="LIC-AUDIT-1",
        status="approved",
        is_online=True,
    )
    db.add(dp)

    # Completed ride with payment & rating
    ride = Ride(
        rider_id=rider.id,
        driver_id=driver.id,
        vehicle_type=VehicleType.BIKE,
        pickup_lat=Decimal("23.8103"),
        pickup_lng=Decimal("90.4125"),
        dest_lat=Decimal("23.7461"),
        dest_lng=Decimal("90.3760"),
        status=RideStatus.COMPLETED,
        fare=Decimal("150.00"),
    )
    db.add(ride)
    db.flush()

    payment = Payment(
        ride_id=ride.id,
        amount=Decimal("150.00"),
        type=PaymentType.RIDE_FARE,
        status=PaymentStatus.RELEASED,
        platform_fee=Decimal("15.00"),
        payout_amount=Decimal("135.00"),
    )
    db.add(payment)

    rating = Rating(
        from_user=rider.id,
        to_user=driver.id,
        ride_id=ride.id,
        score=5,
        comment="Great!",
    )
    db.add(rating)
    db.commit()

    admin_token = create_token({"sub": str(admin.id), "role": "admin"})
    rider_token = create_token({"sub": str(rider.id), "role": "rider"})

    # Non-admin rejected
    fail_res = client.get(
        "/api/v1/admin/reports",
        headers={"Authorization": f"Bearer {rider_token}"},
    )
    assert fail_res.status_code == 403

    # Admin reports fetch
    report_res = client.get(
        "/api/v1/admin/reports",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert report_res.status_code == 200
    stats = report_res.json()
    assert stats["total_users"] == 3
    assert stats["total_drivers"] == 1
    assert stats["active_drivers_online"] == 1
    assert stats["total_rides_completed"] == 1
    assert stats["total_platform_fees"] == 15.0
    assert stats["average_platform_rating"] == 5.0
