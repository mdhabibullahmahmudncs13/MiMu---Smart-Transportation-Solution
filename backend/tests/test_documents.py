import io
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.main import app
from app.models import User, DriverProfile, UserRole, VerificationStatus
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


def test_document_upload_and_admin_approval(client):
    db = TestingSessionLocal()

    # Create a Driver
    driver = User(
        name="Habib Driver",
        phone="01911223344",
        email="habib.driver@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.DRIVER,
    )
    db.add(driver)
    db.flush()

    driver_profile = DriverProfile(
        user_id=driver.id,
        license_no="LIC-998877",
        status=VerificationStatus.PENDING,
    )
    db.add(driver_profile)

    # Create an Admin
    admin = User(
        name="System Admin",
        phone="01799887766",
        email="admin@mimu.com",
        password_hash=hash_password("AdminPass123!"),
        role=UserRole.ADMIN,
    )
    db.add(admin)
    db.commit()

    driver_token = create_token({"sub": str(driver.id), "role": "driver"})
    admin_token = create_token({"sub": str(admin.id), "role": "admin"})

    # 1. Driver uploads document
    dummy_pdf = io.BytesIO(b"%PDF-1.4 dummy pdf content")
    upload_res = client.post(
        "/api/v1/me/documents",
        headers={"Authorization": f"Bearer {driver_token}"},
        data={"doc_type": "driving_license"},
        files={"file": ("license.pdf", dummy_pdf, "application/pdf")},
    )
    assert upload_res.status_code == 201
    doc_data = upload_res.json()
    assert doc_data["status"] == "pending"
    doc_id = doc_data["id"]

    # 2. Non-admin cannot view admin queue
    queue_fail = client.get(
        "/api/v1/admin/verifications",
        headers={"Authorization": f"Bearer {driver_token}"},
    )
    assert queue_fail.status_code == 403

    # 3. Admin views queue
    queue_res = client.get(
        "/api/v1/admin/verifications",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert queue_res.status_code == 200
    assert len(queue_res.json()) >= 1

    # 4. Admin approves document
    approve_res = client.post(
        f"/api/v1/admin/verifications/{doc_id}/approve",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "approved"

    # Verify driver profile was promoted to approved
    db.refresh(driver_profile)
    assert driver_profile.status == VerificationStatus.APPROVED
