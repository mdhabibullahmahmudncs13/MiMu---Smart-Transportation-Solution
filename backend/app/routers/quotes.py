from decimal import Decimal
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    User,
    RentalJob,
    Quote,
    Booking,
    Vehicle,
    UserRole,
    JobStatus,
    QuoteStatus,
    BookingStatus,
    VehicleStatus,
)
from app.schemas import QuoteCreateRequest, QuoteResponse, BookingResponse
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/v1", tags=["Quotes"])


def serialize_quote(quote: Quote, db: Session) -> QuoteResponse:
    owner = db.query(User).filter(User.id == quote.owner_id).first()
    vehicle = db.query(Vehicle).filter(Vehicle.id == quote.vehicle_id).first()
    return QuoteResponse(
        id=quote.id,
        job_id=quote.job_id,
        owner_id=quote.owner_id,
        vehicle_id=quote.vehicle_id,
        price=float(quote.price),
        status=quote.status,
        created_at=quote.created_at,
        owner_name=owner.name if owner else None,
        vehicle_plate=vehicle.plate_no if vehicle else None,
    )


@router.post("/jobs/{job_id}/quotes", response_model=QuoteResponse, status_code=status.HTTP_201_CREATED)
def submit_quote(
    job_id: int,
    req: QuoteCreateRequest,
    current_user: User = Depends(require_role(UserRole.OWNER)),
    db: Session = Depends(get_db),
):
    """Vehicle Owner submits a quote on an open rental job."""
    job = db.query(RentalJob).filter(RentalJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rental job not found")

    if job.status not in [JobStatus.OPEN, JobStatus.QUOTED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job is no longer accepting quotes (status: {job.status.value})",
        )

    # Verify vehicle ownership, approval, and matching vehicle_type
    vehicle = (
        db.query(Vehicle)
        .filter(
            Vehicle.id == req.vehicle_id,
            Vehicle.owner_id == current_user.id,
        )
        .first()
    )
    if not vehicle:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found or not owned by you")

    if vehicle.status != VehicleStatus.APPROVED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle must be verified and approved by admin to submit quotes",
        )

    if vehicle.type != job.vehicle_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Vehicle type '{vehicle.type.value}' does not match job requirement '{job.vehicle_type.value}'",
        )

    quote = Quote(
        job_id=job.id,
        owner_id=current_user.id,
        vehicle_id=vehicle.id,
        price=Decimal(str(req.price)),
        status=QuoteStatus.PENDING,
    )
    db.add(quote)

    # Update job status to QUOTED if still OPEN
    if job.status == JobStatus.OPEN:
        job.status = JobStatus.QUOTED
        db.add(job)

    db.commit()
    db.refresh(quote)
    return serialize_quote(quote, db)


@router.get("/jobs/{job_id}/quotes", response_model=List[QuoteResponse])
def get_job_quotes(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List quotes for a job.
    - Business (job creator) sees all received quotes.
    - Owner sees only their own quotes on the job.
    """
    job = db.query(RentalJob).filter(RentalJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rental job not found")

    query = db.query(Quote).filter(Quote.job_id == job_id)
    if current_user.role == UserRole.BUSINESS and job.business_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    if current_user.role == UserRole.OWNER:
        query = query.filter(Quote.owner_id == current_user.id)

    quotes = query.order_by(Quote.price.asc()).all()
    return [serialize_quote(q, db) for q in quotes]


@router.post("/quotes/{quote_id}/accept", response_model=BookingResponse)
def accept_quote(
    quote_id: int,
    current_user: User = Depends(require_role(UserRole.BUSINESS)),
    db: Session = Depends(get_db),
):
    """
    Business accepts one quote for their job.
    - Locks job status to CONFIRMED.
    - Sets selected quote to ACCEPTED.
    - Automatically sets all competing quotes for that job to DECLINED.
    - Atomically creates the corresponding Booking record.
    """
    quote = db.query(Quote).filter(Quote.id == quote_id).first()
    if not quote:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quote not found")

    job = db.query(RentalJob).filter(RentalJob.id == quote.job_id).first()
    if not job or job.business_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to accept quotes for this job",
        )

    if job.status not in [JobStatus.OPEN, JobStatus.QUOTED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job is already locked (status: {job.status.value})",
        )

    # Atomic transaction
    with db.begin():
        # 1. Accept chosen quote
        quote.status = QuoteStatus.ACCEPTED
        db.add(quote)

        # 2. Decline all other quotes for this job
        competing_quotes = (
            db.query(Quote)
            .filter(Quote.job_id == job.id, Quote.id != quote.id)
            .all()
        )
        for comp in competing_quotes:
            comp.status = QuoteStatus.DECLINED
            db.add(comp)

        # 3. Lock job
        job.status = JobStatus.CONFIRMED
        db.add(job)

        # 4. Create Booking
        booking = Booking(
            job_id=job.id,
            quote_id=quote.id,
            status=BookingStatus.CONFIRMED,
        )
        db.add(booking)

    db.refresh(booking)
    return BookingResponse(
        id=booking.id,
        job_id=booking.job_id,
        quote_id=booking.quote_id,
        status=booking.status,
        created_at=booking.created_at,
        price=float(quote.price),
    )
