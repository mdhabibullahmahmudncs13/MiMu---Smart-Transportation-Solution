from typing import List, Optional
from sqlalchemy import func
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    User,
    UserRole,
    Document,
    DriverProfile,
    Vehicle,
    Ride,
    Booking,
    Payment,
    Rating,
    VerificationStatus,
    VehicleStatus,
    RideStatus,
    BookingStatus,
    PaymentStatus,
)
from app.schemas import (
    DocumentResponse,
    DocumentRejectRequest,
    BookingResponse,
    RideResponse,
    AdminReportsResponse,
)
from app.core.dependencies import require_role
from app.routers.rides import serialize_ride_response
from app.routers.bookings import serialize_booking

router = APIRouter(prefix="/api/v1/admin", tags=["Admin Operations"])


@router.get("/verifications", response_model=List[DocumentResponse])
def get_verification_queue(
    status_filter: Optional[VerificationStatus] = None,
    admin_user=Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    """List document verification queue filtered by status (default: all)."""
    query = db.query(Document)
    if status_filter:
        query = query.filter(Document.status == status_filter)
    return query.order_by(Document.created_at.desc()).all()


@router.post("/verifications/{doc_id}/approve", response_model=DocumentResponse)
def approve_document(
    doc_id: int,
    admin_user=Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    """Approve a document and update associated driver profile or vehicle status."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    doc.status = VerificationStatus.APPROVED
    doc.reject_reason = None
    db.add(doc)

    if doc.vehicle_id:
        vehicle = db.query(Vehicle).filter(Vehicle.id == doc.vehicle_id).first()
        if vehicle:
            vehicle.status = VehicleStatus.APPROVED
            db.add(vehicle)

    driver_profile = db.query(DriverProfile).filter(DriverProfile.user_id == doc.user_id).first()
    if driver_profile and doc.doc_type in ["license", "driving_license", "nid"]:
        driver_profile.status = VerificationStatus.APPROVED
        db.add(driver_profile)

    db.commit()
    db.refresh(doc)
    return doc


@router.post("/verifications/{doc_id}/reject", response_model=DocumentResponse)
def reject_document(
    doc_id: int,
    req: DocumentRejectRequest,
    admin_user=Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    """Reject a document with a mandatory reason."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    doc.status = VerificationStatus.REJECTED
    doc.reject_reason = req.reject_reason
    db.add(doc)

    if doc.vehicle_id:
        vehicle = db.query(Vehicle).filter(Vehicle.id == doc.vehicle_id).first()
        if vehicle:
            vehicle.status = VehicleStatus.REJECTED
            db.add(vehicle)

    driver_profile = db.query(DriverProfile).filter(DriverProfile.user_id == doc.user_id).first()
    if driver_profile and doc.doc_type in ["license", "driving_license", "nid"]:
        driver_profile.status = VerificationStatus.REJECTED
        db.add(driver_profile)

    db.commit()
    db.refresh(doc)
    return doc


@router.get("/bookings", response_model=List[BookingResponse])
def get_all_bookings_audit(
    admin_user=Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    """Admin oversight: list all rental bookings across the platform."""
    bookings = db.query(Booking).order_by(Booking.created_at.desc()).all()
    return [serialize_booking(b, db) for b in bookings]


@router.get("/rides", response_model=List[RideResponse])
def get_all_rides_audit(
    admin_user=Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    """Admin oversight: list all rides across the platform."""
    rides = db.query(Ride).order_by(Ride.created_at.desc()).all()
    return [serialize_ride_response(r, db) for r in rides]


@router.get("/reports", response_model=AdminReportsResponse)
def get_platform_reports(
    admin_user=Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    """Platform aggregated statistics: users, completed rides/rentals, revenue, and average ratings."""
    total_users = db.query(User).count()
    total_drivers = db.query(User).filter(User.role == UserRole.DRIVER).count()
    active_drivers_online = db.query(DriverProfile).filter(DriverProfile.is_online == True).count()

    total_rides_completed = db.query(Ride).filter(Ride.status == RideStatus.COMPLETED).count()
    total_rental_bookings_completed = db.query(Booking).filter(Booking.status == BookingStatus.COMPLETED).count()

    # Sum of platform fees collected
    fee_sum = (
        db.query(func.sum(Payment.platform_fee))
        .filter(Payment.status == PaymentStatus.RELEASED)
        .scalar()
    )
    total_platform_fees = float(fee_sum) if fee_sum else 0.0

    # Average score across all ratings
    avg_score = db.query(func.avg(Rating.score)).scalar()
    average_platform_rating = float(round(avg_score, 2)) if avg_score else 5.0

    return AdminReportsResponse(
        total_users=total_users,
        total_drivers=total_drivers,
        active_drivers_online=active_drivers_online,
        total_rides_completed=total_rides_completed,
        total_rental_bookings_completed=total_rental_bookings_completed,
        total_platform_fees=total_platform_fees,
        average_platform_rating=average_platform_rating,
    )
