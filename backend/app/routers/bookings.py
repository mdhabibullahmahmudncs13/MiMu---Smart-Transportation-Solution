from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Booking, RentalJob, Quote, UserRole, BookingStatus
from app.schemas import BookingResponse, JobResponse, DeliveryProofRequest
from app.core.dependencies import get_current_user, require_role
from app.services.payment_service import release_held_payment

router = APIRouter(prefix="/api/v1/bookings", tags=["Bookings"])


def serialize_booking(b: Booking, db: Session) -> BookingResponse:
    job = db.query(RentalJob).filter(RentalJob.id == b.job_id).first()
    quote = db.query(Quote).filter(Quote.id == b.quote_id).first()

    job_res = None
    if job:
        job_res = JobResponse(
            id=job.id,
            business_id=job.business_id,
            vehicle_type=job.vehicle_type,
            route_or_site=job.route_or_site,
            start_date=job.start_date,
            details=job.details,
            status=job.status,
            created_at=job.created_at,
        )

    return BookingResponse(
        id=b.id,
        job_id=b.job_id,
        quote_id=b.quote_id,
        status=b.status,
        started_at=b.started_at,
        completed_at=b.completed_at,
        delivery_proof=b.delivery_proof,
        created_at=b.created_at,
        job=job_res,
        price=float(quote.price) if quote else None,
    )


@router.get("", response_model=List[BookingResponse])
def get_user_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List bookings relevant to the caller."""
    if current_user.role == UserRole.ADMIN:
        bookings = db.query(Booking).order_by(Booking.created_at.desc()).all()
    elif current_user.role == UserRole.BUSINESS:
        bookings = (
            db.query(Booking)
            .join(RentalJob, Booking.job_id == RentalJob.id)
            .filter(RentalJob.business_id == current_user.id)
            .order_by(Booking.created_at.desc())
            .all()
        )
    elif current_user.role == UserRole.OWNER:
        bookings = (
            db.query(Booking)
            .join(Quote, Booking.quote_id == Quote.id)
            .filter(Quote.owner_id == current_user.id)
            .order_by(Booking.created_at.desc())
            .all()
        )
    else:
        bookings = []

    return [serialize_booking(b, db) for b in bookings]


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get single booking details."""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
    return serialize_booking(booking, db)


@router.post("/{booking_id}/start", response_model=BookingResponse)
def start_booking(
    booking_id: int,
    current_user: User = Depends(require_role(UserRole.OWNER)),
    db: Session = Depends(get_db),
):
    """
    Vehicle Owner marks the job as started.
    - Transitions booking status to IN_PROGRESS.
    - Automatically releases held advance payment to the owner minus platform commission.
    """
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    quote = db.query(Quote).filter(Quote.id == booking.quote_id).first()
    if not quote or quote.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    if booking.status != BookingStatus.CONFIRMED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Booking must be in 'confirmed' status to start (current: {booking.status.value})",
        )

    booking.status = BookingStatus.IN_PROGRESS
    booking.started_at = datetime.utcnow()
    db.add(booking)

    # Release advance payment if present and held
    release_held_payment(db, booking.id)

    db.commit()
    db.refresh(booking)
    return serialize_booking(booking, db)


@router.post("/{booking_id}/deliver", response_model=BookingResponse)
def submit_delivery_proof(
    booking_id: int,
    req: DeliveryProofRequest,
    current_user: User = Depends(require_role(UserRole.OWNER)),
    db: Session = Depends(get_db),
):
    """Vehicle Owner submits proof of delivery."""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    quote = db.query(Quote).filter(Quote.id == booking.quote_id).first()
    if not quote or quote.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    if booking.status != BookingStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Booking must be 'in_progress' to submit delivery proof (current: {booking.status.value})",
        )

    booking.delivery_proof = req.proof
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking, db)


@router.post("/{booking_id}/confirm", response_model=BookingResponse)
def confirm_delivery(
    booking_id: int,
    current_user: User = Depends(require_role(UserRole.BUSINESS)),
    db: Session = Depends(get_db),
):
    """Business confirms delivery and marks booking as completed."""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    job = db.query(RentalJob).filter(RentalJob.id == booking.job_id).first()
    if not job or job.business_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    if not booking.delivery_proof:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot confirm delivery before the owner submits delivery proof",
        )

    booking.status = BookingStatus.COMPLETED
    booking.completed_at = datetime.utcnow()
    job.status = "completed"
    db.add(booking)
    db.add(job)
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking, db)
