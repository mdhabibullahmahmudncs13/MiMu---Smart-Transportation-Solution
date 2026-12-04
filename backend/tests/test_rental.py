import pytest
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.main import app
from app.models import (
    User,
    Vehicle,
    RentalJob,
    Quote,
    Booking,
    UserRole,
    VehicleType,
    VehicleStatus,
    JobStatus,
    QuoteStatus,
    BookingStatus,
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


def test_complete_rental_job_flow(client):
    db = TestingSessionLocal()

    # 1. Setup Business User
    business = User(
        name="Apex Industrial Ltd",
        phone="01711998877",
        email="apex@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.BUSINESS,
    )
    db.add(business)

    # 2. Setup Vehicle Owner with an approved Truck
    owner1 = User(
        name="Tareq Fleet",
        phone="01811998877",
        email="tareq@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.OWNER,
    )
    db.add(owner1)
    db.flush()

    truck1 = Vehicle(
        owner_id=owner1.id,
        type=VehicleType.TRUCK,
        plate_no="DHA-TA-9999",
        capacity=20,
        status=VehicleStatus.APPROVED,
    )
    db.add(truck1)

    # 3. Setup Competing Owner with an approved Truck
    owner2 = User(
        name="Babul Transport",
        phone="01911998877",
        email="babul@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.OWNER,
    )
    db.add(owner2)
    db.flush()

    truck2 = Vehicle(
        owner_id=owner2.id,
        type=VehicleType.TRUCK,
        plate_no="DHA-TA-8888",
        capacity=25,
        status=VehicleStatus.APPROVED,
    )
    db.add(truck2)
    db.commit()

    biz_token = create_token({"sub": str(business.id), "role": "business"})
    owner1_token = create_token({"sub": str(owner1.id), "role": "owner"})
    owner2_token = create_token({"sub": str(owner2.id), "role": "owner"})

    # Step A: Business posts rental job
    job_payload = {
        "vehicle_type": "truck",
        "route_or_site": "Chittagong Port to Gazipur",
        "start_date": str(date.today()),
        "details": "20 tons steel rebar",
    }
    job_res = client.post(
        "/api/v1/jobs",
        headers={"Authorization": f"Bearer {biz_token}"},
        json=job_payload,
    )
    assert job_res.status_code == 201
    job_id = job_res.json()["id"]

    # Step B: Owner 1 submits Quote (৳25,000)
    q1_res = client.post(
        f"/api/v1/jobs/{job_id}/quotes",
        headers={"Authorization": f"Bearer {owner1_token}"},
        json={"vehicle_id": truck1.id, "price": 25000.0},
    )
    assert q1_res.status_code == 201
    q1_id = q1_res.json()["id"]

    # Step C: Owner 2 submits Quote (৳28,000)
    q2_res = client.post(
        f"/api/v1/jobs/{job_id}/quotes",
        headers={"Authorization": f"Bearer {owner2_token}"},
        json={"vehicle_id": truck2.id, "price": 28000.0},
    )
    assert q2_res.status_code == 201
    q2_id = q2_res.json()["id"]

    # Step D: Business accepts Owner 1's quote
    accept_res = client.post(
        f"/api/v1/quotes/{q1_id}/accept",
        headers={"Authorization": f"Bearer {biz_token}"},
    )
    assert accept_res.status_code == 200
    booking_id = accept_res.json()["id"]

    # Verify Owner 2's quote was automatically declined
    db.expire_all()
    competing_q = db.query(Quote).filter(Quote.id == q2_id).first()
    assert competing_q.status == QuoteStatus.DECLINED

    # Step E: Owner 1 starts booking
    start_res = client.post(
        f"/api/v1/bookings/{booking_id}/start",
        headers={"Authorization": f"Bearer {owner1_token}"},
    )
    assert start_res.status_code == 200
    assert start_res.json()["status"] == "in_progress"

    # Step F: Owner 1 submits delivery proof
    proof_res = client.post(
        f"/api/v1/bookings/{booking_id}/deliver",
        headers={"Authorization": f"Bearer {owner1_token}"},
        json={"proof": "https://mimu.storage/proofs/delivery_receipt_123.jpg"},
    )
    assert proof_res.status_code == 200
    assert proof_res.json()["delivery_proof"] is not None

    # Step G: Business confirms delivery
    confirm_res = client.post(
        f"/api/v1/bookings/{booking_id}/confirm",
        headers={"Authorization": f"Bearer {biz_token}"},
    )
    assert confirm_res.status_code == 200
    assert confirm_res.json()["status"] == "completed"
