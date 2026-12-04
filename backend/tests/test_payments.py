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
    Booking,
    RentalJob,
    Quote,
    Payment,
    UserRole,
    PaymentStatus,
    PaymentType,
    RideStatus,
    BookingStatus,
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


def test_ride_payment_lifecycle_and_commission(client):
    db = TestingSessionLocal()

    rider = User(
        name="Rider Pay",
        phone="01799112233",
        email="riderpay@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.RIDER,
    )
    db.add(rider)
    db.flush()

    ride = Ride(
        rider_id=rider.id,
        vehicle_type=VehicleType.BIKE,
        pickup_lat=Decimal("23.8103"),
        pickup_lng=Decimal("90.4125"),
        dest_lat=Decimal("23.7461"),
        dest_lng=Decimal("90.3760"),
        fare=Decimal("120.00"),
        status=RideStatus.COMPLETED,
    )
    db.add(ride)
    db.commit()

    rider_token = create_token({"sub": str(rider.id), "role": "rider"})

    # 1. Initiate payment for ride fare (৳120)
    init_res = client.post(
        "/api/v1/payments/initiate",
        headers={"Authorization": f"Bearer {rider_token}"},
        json={
            "ride_id": ride.id,
            "amount": 120.0,
            "type": "ride_fare",
        },
    )
    assert init_res.status_code == 201
    pay_data = init_res.json()
    assert pay_data["status"] == "pending"
    assert pay_data["checkout_token"].startswith("fake_tok_")
    payment_id = pay_data["id"]

    # 2. Confirm checkout
    confirm_res = client.post(
        f"/api/v1/payments/{payment_id}/confirm",
        headers={"Authorization": f"Bearer {rider_token}"},
    )
    assert confirm_res.status_code == 200
    confirmed_data = confirm_res.json()
    assert confirmed_data["status"] == "released"
    # Commission check (10% of 120 = 12.00, Payout = 108.00)
    assert confirmed_data["platform_fee"] == 12.0
    assert confirmed_data["payout_amount"] == 108.0


def test_rental_advance_hold_and_release_on_start(client):
    db = TestingSessionLocal()

    business = User(
        name="Biz Pay",
        phone="01899112233",
        email="bizpay@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.BUSINESS,
    )
    owner = User(
        name="Owner Pay",
        phone="01999112233",
        email="ownerpay@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.OWNER,
    )
    db.add_all([business, owner])
    db.flush()

    job = RentalJob(
        business_id=business.id,
        vehicle_type=VehicleType.TRUCK,
        route_or_site="Dhaka to Sylhet",
        start_date="2026-12-01",
    )
    db.add(job)
    db.flush()

    quote = Quote(
        job_id=job.id,
        owner_id=owner.id,
        vehicle_id=1,
        price=Decimal("10000.00"),
    )
    db.add(quote)
    db.flush()

    booking = Booking(
        job_id=job.id,
        quote_id=quote.id,
        status=BookingStatus.CONFIRMED,
    )
    db.add(booking)
    db.commit()

    biz_token = create_token({"sub": str(business.id), "role": "business"})
    owner_token = create_token({"sub": str(owner.id), "role": "owner"})

    # 1. Business initiates advance payment (৳3,000)
    init_res = client.post(
        "/api/v1/payments/initiate",
        headers={"Authorization": f"Bearer {biz_token}"},
        json={
            "booking_id": booking.id,
            "amount": 3000.0,
            "type": "rental_advance",
        },
    )
    assert init_res.status_code == 201
    pay_id = init_res.json()["id"]

    # 2. Business confirms payment -> advance is HELD
    confirm_res = client.post(
        f"/api/v1/payments/{pay_id}/confirm",
        headers={"Authorization": f"Bearer {biz_token}"},
    )
    assert confirm_res.status_code == 200
    assert confirm_res.json()["status"] == "held"

    # 3. Owner starts booking -> advance automatically transitions to RELEASED
    start_res = client.post(
        f"/api/v1/bookings/{booking.id}/start",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert start_res.status_code == 200
    assert start_res.json()["status"] == "in_progress"

    # Verify payment status in DB is released with commission deducted (10% of 3000 = 300)
    db.expire_all()
    pay_record = db.query(Payment).filter(Payment.id == pay_id).first()
    assert pay_record.status == PaymentStatus.RELEASED
    assert float(pay_record.platform_fee) == 300.0
    assert float(pay_record.payout_amount) == 2700.0
