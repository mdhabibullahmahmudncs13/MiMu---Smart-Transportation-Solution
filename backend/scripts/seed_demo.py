import os
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

# Ensure backend root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app.models import (
    User,
    DriverProfile,
    Vehicle,
    Document,
    RentalJob,
    Quote,
    Booking,
    Ride,
    Payment,
    Rating,
    Notification,
    UserRole,
    VerificationStatus,
    VehicleStatus,
    VehicleType,
    JobStatus,
    QuoteStatus,
    BookingStatus,
    RideStatus,
    PaymentType,
    PaymentStatus,
)
from app.core.security import hash_password


def seed():
    print("🌱 Seeding MiMu demo database...")
    db = SessionLocal()

    # Drop and re-create all tables for a pristine demo state
    Base.metadata.create_all(bind=engine)

    # 1. Admin
    admin = User(
        name="MiMu Super Admin",
        phone="01700000001",
        email="admin@mimu.com",
        password_hash=hash_password("AdminPass123!"),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db.add(admin)

    # 2. Riders
    rider1 = User(
        name="Habib Rider",
        phone="01711111111",
        email="habib.rider@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.RIDER,
        is_active=True,
    )
    rider2 = User(
        name="Sultana Parveen",
        phone="01722222222",
        email="sultana@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.RIDER,
        is_active=True,
    )
    db.add_all([rider1, rider2])
    db.flush()

    # 3. Drivers with profiles and vehicles
    driver1 = User(
        name="Karim Bike Driver",
        phone="01811111111",
        email="karim.driver@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.DRIVER,
        is_active=True,
    )
    db.add(driver1)
    db.flush()

    dp1 = DriverProfile(
        user_id=driver1.id,
        license_no="DL-DHA-9081",
        status=VerificationStatus.APPROVED,
        is_online=True,
        last_lat=Decimal("23.8105"),
        last_lng=Decimal("90.4120"),
    )
    v1 = Vehicle(
        owner_id=driver1.id,
        type=VehicleType.BIKE,
        plate_no="DHA-HA-1122",
        capacity=1,
        status=VehicleStatus.APPROVED,
    )
    db.add_all([dp1, v1])

    driver2 = User(
        name="Jashim Car Driver",
        phone="01822222222",
        email="jashim.driver@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.DRIVER,
        is_active=True,
    )
    db.add(driver2)
    db.flush()

    dp2 = DriverProfile(
        user_id=driver2.id,
        license_no="DL-DHA-7744",
        status=VerificationStatus.APPROVED,
        is_online=True,
        last_lat=Decimal("23.7500"),
        last_lng=Decimal("90.3800"),
    )
    v2 = Vehicle(
        owner_id=driver2.id,
        type=VehicleType.CAR,
        plate_no="DHA-GA-3344",
        capacity=4,
        status=VehicleStatus.APPROVED,
    )
    db.add_all([dp2, v2])

    # 4. Vehicle Owners with Heavy Vehicles
    owner1 = User(
        name="Bhaiya Logistics (Babul)",
        phone="01911111111",
        email="babul.owner@example.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.OWNER,
        is_active=True,
    )
    db.add(owner1)
    db.flush()

    truck1 = Vehicle(
        owner_id=owner1.id,
        type=VehicleType.TRUCK,
        plate_no="DHA-TA-5566",
        capacity=20,
        status=VehicleStatus.APPROVED,
    )
    db.add(truck1)

    # 5. Business
    business = User(
        name="Bashundhara Cement Ltd",
        phone="01611111111",
        email="procurement@bashundhara.com",
        password_hash=hash_password("Pass123!"),
        role=UserRole.BUSINESS,
        is_active=True,
    )
    db.add(business)
    db.flush()

    # 6. Sample Open Rental Job
    job = RentalJob(
        business_id=business.id,
        vehicle_type=VehicleType.TRUCK,
        route_or_site="Mongla Port to Narayanganj Silo",
        start_date=date.today() + timedelta(days=2),
        details="500 bags of Portland Composite Cement. Flatbed truck required.",
        status=JobStatus.OPEN,
    )
    db.add(job)

    db.commit()
    print("✅ Seed completed successfully! Created Admin, Riders, Drivers, Heavy Vehicles, and Business Jobs.")


if __name__ == "__main__":
    seed()
