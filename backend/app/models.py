import enum
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Enum,
    ForeignKey, DECIMAL, Text, Date, SmallInteger, Index, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base


# -----------------------------------------------------------------------------
# Enums
# -----------------------------------------------------------------------------
class UserRole(str, enum.Enum):
    RIDER = "rider"
    DRIVER = "driver"
    OWNER = "owner"
    BUSINESS = "business"
    ADMIN = "admin"


class VerificationStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class VehicleType(str, enum.Enum):
    BIKE = "bike"
    CAR = "car"
    BUS = "bus"
    TRUCK = "truck"
    INDUSTRIAL = "industrial"


class VehicleStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    INACTIVE = "inactive"


class RideStatus(str, enum.Enum):
    REQUESTED = "requested"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class JobStatus(str, enum.Enum):
    OPEN = "open"
    QUOTED = "quoted"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class QuoteStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"


class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PaymentType(str, enum.Enum):
    RIDE_FARE = "ride_fare"
    RENTAL_ADVANCE = "rental_advance"
    RENTAL_BALANCE = "rental_balance"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    HELD = "held"
    RELEASED = "released"
    REFUNDED = "refunded"
    FAILED = "failed"


def SqlEnum(enum_cls, name=None):
    return Enum(
        enum_cls,
        values_callable=lambda x: [e.value for e in x],
        name=name or enum_cls.__name__.lower(),
    )


# -----------------------------------------------------------------------------
# 1. Users
# -----------------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), nullable=False)
    phone = Column(String(20), nullable=True, unique=True, index=True)
    email = Column(String(120), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=True)
    role = Column(SqlEnum(UserRole), nullable=False)
    google_id = Column(String(255), nullable=True, unique=True, index=True)
    avatar_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    driver_profile = relationship("DriverProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    vehicles = relationship("Vehicle", back_populates="owner", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    rides_as_rider = relationship("Ride", foreign_keys="Ride.rider_id", back_populates="rider")
    rides_as_driver = relationship("Ride", foreign_keys="Ride.driver_id", back_populates="driver")
    rental_jobs = relationship("RentalJob", back_populates="business")
    quotes = relationship("Quote", back_populates="owner")
    ratings_given = relationship("Rating", foreign_keys="Rating.from_user", back_populates="giver")
    ratings_received = relationship("Rating", foreign_keys="Rating.to_user", back_populates="receiver")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


# -----------------------------------------------------------------------------
# 2. Driver Profiles
# -----------------------------------------------------------------------------
class DriverProfile(Base):
    __tablename__ = "driver_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    license_no = Column(String(60), nullable=False)
    status = Column(SqlEnum(VerificationStatus), nullable=False, default=VerificationStatus.PENDING)
    is_online = Column(Boolean, nullable=False, default=False)
    last_lat = Column(DECIMAL(9, 6), nullable=True)
    last_lng = Column(DECIMAL(9, 6), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="driver_profile")

    __table_args__ = (
        Index("idx_driver_online_status", "is_online", "status"),
    )


# -----------------------------------------------------------------------------
# 3. Vehicles
# -----------------------------------------------------------------------------
class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = Column(SqlEnum(VehicleType), nullable=False)
    plate_no = Column(String(30), nullable=False, unique=True)
    capacity = Column(SmallInteger, nullable=True)
    status = Column(SqlEnum(VehicleStatus), nullable=False, default=VehicleStatus.PENDING)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="vehicles")
    documents = relationship("Document", back_populates="vehicle")
    rides = relationship("Ride", back_populates="vehicle")
    quotes = relationship("Quote", back_populates="vehicle")


# -----------------------------------------------------------------------------
# 4. Documents
# -----------------------------------------------------------------------------
class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id", ondelete="SET NULL"), nullable=True)
    doc_type = Column(String(60), nullable=False)
    file_url = Column(String(500), nullable=False)
    status = Column(SqlEnum(VerificationStatus), nullable=False, default=VerificationStatus.PENDING)
    reject_reason = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="documents")
    vehicle = relationship("Vehicle", back_populates="documents")


# -----------------------------------------------------------------------------
# 5. Rides
# -----------------------------------------------------------------------------
class Ride(Base):
    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rider_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    pickup_lat = Column(DECIMAL(9, 6), nullable=False)
    pickup_lng = Column(DECIMAL(9, 6), nullable=False)
    pickup_label = Column(String(255), nullable=True)
    dest_lat = Column(DECIMAL(9, 6), nullable=False)
    dest_lng = Column(DECIMAL(9, 6), nullable=False)
    dest_label = Column(String(255), nullable=True)
    vehicle_type = Column(SqlEnum(VehicleType), nullable=False)
    fare = Column(DECIMAL(12, 2), nullable=True)
    status = Column(SqlEnum(RideStatus), nullable=False, default=RideStatus.REQUESTED)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    rider = relationship("User", foreign_keys=[rider_id], back_populates="rides_as_rider")
    driver = relationship("User", foreign_keys=[driver_id], back_populates="rides_as_driver")
    vehicle = relationship("Vehicle", back_populates="rides")
    locations = relationship("RideLocation", back_populates="ride", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="ride")
    ratings = relationship("Rating", back_populates="ride")

    __table_args__ = (
        Index("idx_ride_rider_status", "rider_id", "status"),
        Index("idx_ride_driver_status", "driver_id", "status"),
    )


# -----------------------------------------------------------------------------
# 6. Ride Locations
# -----------------------------------------------------------------------------
class RideLocation(Base):
    __tablename__ = "ride_locations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer, ForeignKey("rides.id", ondelete="CASCADE"), nullable=False)
    lat = Column(DECIMAL(9, 6), nullable=False)
    lng = Column(DECIMAL(9, 6), nullable=False)
    recorded_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    ride = relationship("Ride", back_populates="locations")

    __table_args__ = (
        Index("idx_rloc_ride_time", "ride_id", "recorded_at"),
    )


# -----------------------------------------------------------------------------
# 7. Rental Jobs
# -----------------------------------------------------------------------------
class RentalJob(Base):
    __tablename__ = "rental_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    vehicle_type = Column(SqlEnum(VehicleType), nullable=False)
    route_or_site = Column(String(255), nullable=False)
    start_date = Column(Date, nullable=False)
    details = Column(Text, nullable=True)
    status = Column(SqlEnum(JobStatus), nullable=False, default=JobStatus.OPEN)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    business = relationship("User", back_populates="rental_jobs")
    quotes = relationship("Quote", back_populates="job", cascade="all, delete-orphan")
    booking = relationship("Booking", back_populates="job", uselist=False)

    __table_args__ = (
        Index("idx_job_type_status", "vehicle_type", "status"),
    )


# -----------------------------------------------------------------------------
# 8. Quotes
# -----------------------------------------------------------------------------
class Quote(Base):
    __tablename__ = "quotes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("rental_jobs.id"), nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    price = Column(DECIMAL(12, 2), nullable=False)
    status = Column(SqlEnum(QuoteStatus), nullable=False, default=QuoteStatus.PENDING)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    job = relationship("RentalJob", back_populates="quotes")
    owner = relationship("User", back_populates="quotes")
    vehicle = relationship("Vehicle", back_populates="quotes")
    booking = relationship("Booking", back_populates="quote", uselist=False)

    __table_args__ = (
        Index("idx_quote_job_status", "job_id", "status"),
    )


# -----------------------------------------------------------------------------
# 9. Bookings
# -----------------------------------------------------------------------------
class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(Integer, ForeignKey("rental_jobs.id"), nullable=False, unique=True)
    quote_id = Column(Integer, ForeignKey("quotes.id"), nullable=False, unique=True)
    status = Column(SqlEnum(BookingStatus), nullable=False, default=BookingStatus.PENDING)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    delivery_proof = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    job = relationship("RentalJob", back_populates="booking")
    quote = relationship("Quote", back_populates="booking")
    payments = relationship("Payment", back_populates="booking")
    ratings = relationship("Rating", back_populates="booking")


# -----------------------------------------------------------------------------
# 10. Payments
# -----------------------------------------------------------------------------
class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=True)
    ride_id = Column(Integer, ForeignKey("rides.id"), nullable=True)
    amount = Column(DECIMAL(12, 2), nullable=False)
    type = Column(SqlEnum(PaymentType), nullable=False)
    method = Column(String(30), nullable=False, default="simulated")
    status = Column(SqlEnum(PaymentStatus), nullable=False, default=PaymentStatus.PENDING)
    platform_fee = Column(DECIMAL(12, 2), nullable=False, default=0.00)
    payout_amount = Column(DECIMAL(12, 2), nullable=False, default=0.00)
    checkout_token = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    booking = relationship("Booking", back_populates="payments")
    ride = relationship("Ride", back_populates="payments")

    __table_args__ = (
        CheckConstraint("booking_id IS NOT NULL OR ride_id IS NOT NULL", name="chk_pay_ref"),
    )


# -----------------------------------------------------------------------------
# 11. Ratings
# -----------------------------------------------------------------------------
class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    from_user = Column(Integer, ForeignKey("users.id"), nullable=False)
    to_user = Column(Integer, ForeignKey("users.id"), nullable=False)
    ride_id = Column(Integer, ForeignKey("rides.id"), nullable=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=True)
    score = Column(SmallInteger, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    giver = relationship("User", foreign_keys=[from_user], back_populates="ratings_given")
    receiver = relationship("User", foreign_keys=[to_user], back_populates="ratings_received")
    ride = relationship("Ride", back_populates="ratings")
    booking = relationship("Booking", back_populates="ratings")

    __table_args__ = (
        CheckConstraint("ride_id IS NOT NULL OR booking_id IS NOT NULL", name="chk_rating_ref"),
        CheckConstraint("score BETWEEN 1 AND 5", name="chk_rating_score"),
    )


# -----------------------------------------------------------------------------
# 12. Notifications
# -----------------------------------------------------------------------------
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(120), nullable=False)
    body = Column(Text, nullable=False)
    is_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")

    __table_args__ = (
        Index("idx_notif_user_unread", "user_id", "is_read"),
    )
