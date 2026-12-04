from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from app.models import (
    UserRole,
    VerificationStatus,
    VehicleType,
    VehicleStatus,
    RideStatus,
    JobStatus,
    QuoteStatus,
    BookingStatus,
    PaymentType,
    PaymentStatus,
)


# -----------------------------------------------------------------------------
# Auth Schemas
# -----------------------------------------------------------------------------
class UserRegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=8, max_length=20)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)
    role: UserRole

    # Driver-specific field if registering as a driver
    license_no: Optional[str] = Field(None, max_length=60)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class GoogleAuthRequest(BaseModel):
    """Accepts a Google ID token OR an OAuth access token (mobile) plus an optional role for new users."""
    id_token: Optional[str] = None       # from Google Sign-In (web / GSI button)
    access_token: Optional[str] = None   # from Flet / mobile OAuth flow
    role: Optional[UserRole] = UserRole.RIDER


class GoogleAuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    is_new_user: bool
    user: "UserResponse"


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenRefreshRequest(BaseModel):
    refresh_token: str


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


# -----------------------------------------------------------------------------
# User Profile Schemas
# -----------------------------------------------------------------------------
class UserResponse(BaseModel):
    id: int
    name: str
    phone: Optional[str] = None
    email: str
    role: UserRole
    is_active: bool
    avatar_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfileUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=120)
    phone: Optional[str] = Field(None, min_length=8, max_length=20)


# -----------------------------------------------------------------------------
# Document & Verification Schemas
# -----------------------------------------------------------------------------
class DocumentResponse(BaseModel):
    id: int
    user_id: int
    vehicle_id: Optional[int] = None
    doc_type: str
    status: VerificationStatus
    reject_reason: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentRejectRequest(BaseModel):
    reject_reason: str = Field(..., min_length=3, max_length=255)


# -----------------------------------------------------------------------------
# Vehicle Schemas
# -----------------------------------------------------------------------------
class VehicleCreateRequest(BaseModel):
    type: VehicleType
    plate_no: str = Field(..., min_length=3, max_length=30)
    capacity: Optional[int] = Field(None, ge=1, le=100)


class VehicleUpdateRequest(BaseModel):
    capacity: Optional[int] = Field(None, ge=1, le=100)
    status: Optional[VehicleStatus] = None


class VehicleResponse(BaseModel):
    id: int
    owner_id: int
    type: VehicleType
    plate_no: str
    capacity: Optional[int]
    status: VehicleStatus
    created_at: datetime

    class Config:
        from_attributes = True


# -----------------------------------------------------------------------------
# Driver Status & Location Schemas
# -----------------------------------------------------------------------------
class DriverStatusResponse(BaseModel):
    user_id: int
    license_no: str
    status: VerificationStatus
    is_online: bool
    last_lat: Optional[float] = None
    last_lng: Optional[float] = None

    class Config:
        from_attributes = True


class DriverLocationUpdate(BaseModel):
    lat: float = Field(..., ge=-90.0, le=90.0)
    lng: float = Field(..., ge=-180.0, le=180.0)


# -----------------------------------------------------------------------------
# Ride Schemas
# -----------------------------------------------------------------------------
class RideCreateRequest(BaseModel):
    vehicle_type: VehicleType
    pickup_lat: float = Field(..., ge=-90.0, le=90.0)
    pickup_lng: float = Field(..., ge=-180.0, le=180.0)
    pickup_label: Optional[str] = Field(None, max_length=255)
    dest_lat: float = Field(..., ge=-90.0, le=90.0)
    dest_lng: float = Field(..., ge=-180.0, le=180.0)
    dest_label: Optional[str] = Field(None, max_length=255)


class RideLocationBreadcrumb(BaseModel):
    lat: float
    lng: float
    recorded_at: datetime

    class Config:
        from_attributes = True


class RideDriverInfo(BaseModel):
    id: int
    name: str
    phone: str
    vehicle_plate: Optional[str] = None
    last_lat: Optional[float] = None
    last_lng: Optional[float] = None


class RideResponse(BaseModel):
    id: int
    rider_id: int
    driver_id: Optional[int] = None
    vehicle_id: Optional[int] = None
    pickup_lat: float
    pickup_lng: float
    pickup_label: Optional[str]
    dest_lat: float
    dest_lng: float
    dest_label: Optional[str]
    vehicle_type: VehicleType
    fare: Optional[float] = None
    status: RideStatus
    created_at: datetime
    updated_at: datetime
    driver: Optional[RideDriverInfo] = None
    last_location: Optional[RideLocationBreadcrumb] = None

    class Config:
        from_attributes = True


# -----------------------------------------------------------------------------
# Rental Job Schemas
# -----------------------------------------------------------------------------
class JobCreateRequest(BaseModel):
    vehicle_type: VehicleType
    route_or_site: str = Field(..., min_length=3, max_length=255)
    start_date: date
    details: Optional[str] = None


class JobResponse(BaseModel):
    id: int
    business_id: int
    vehicle_type: VehicleType
    route_or_site: str
    start_date: date
    details: Optional[str] = None
    status: JobStatus
    created_at: datetime
    quote_count: Optional[int] = 0

    class Config:
        from_attributes = True


# -----------------------------------------------------------------------------
# Quote Schemas
# -----------------------------------------------------------------------------
class QuoteCreateRequest(BaseModel):
    vehicle_id: int
    price: float = Field(..., gt=0)


class QuoteResponse(BaseModel):
    id: int
    job_id: int
    owner_id: int
    vehicle_id: int
    price: float
    status: QuoteStatus
    created_at: datetime
    owner_name: Optional[str] = None
    vehicle_plate: Optional[str] = None

    class Config:
        from_attributes = True


# -----------------------------------------------------------------------------
# Booking Schemas
# -----------------------------------------------------------------------------
class BookingResponse(BaseModel):
    id: int
    job_id: int
    quote_id: int
    status: BookingStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    delivery_proof: Optional[str] = None
    created_at: datetime
    job: Optional[JobResponse] = None
    price: Optional[float] = None

    class Config:
        from_attributes = True


class DeliveryProofRequest(BaseModel):
    proof: str = Field(..., min_length=3, max_length=500)


# -----------------------------------------------------------------------------
# Payment Schemas
# -----------------------------------------------------------------------------
class PaymentInitiateRequest(BaseModel):
    booking_id: Optional[int] = None
    ride_id: Optional[int] = None
    amount: float = Field(..., gt=0)
    type: PaymentType


class PaymentResponse(BaseModel):
    id: int
    booking_id: Optional[int] = None
    ride_id: Optional[int] = None
    amount: float
    type: PaymentType
    method: str
    status: PaymentStatus
    platform_fee: float
    payout_amount: float
    checkout_token: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# -----------------------------------------------------------------------------
# Rating Schemas
# -----------------------------------------------------------------------------
class RatingCreateRequest(BaseModel):
    ride_id: Optional[int] = None
    booking_id: Optional[int] = None
    score: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)


class RatingResponse(BaseModel):
    id: int
    from_user: int
    to_user: int
    ride_id: Optional[int] = None
    booking_id: Optional[int] = None
    score: int
    comment: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# -----------------------------------------------------------------------------
# Notification Schemas
# -----------------------------------------------------------------------------
class NotificationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    body: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


# -----------------------------------------------------------------------------
# Admin Analytics & Overview Schemas
# -----------------------------------------------------------------------------
class AdminReportsResponse(BaseModel):
    total_users: int
    total_drivers: int
    active_drivers_online: int
    total_rides_completed: int
    total_rental_bookings_completed: int
    total_platform_fees: float
    average_platform_rating: float
