from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Rating, Ride, Booking, Quote, RentalJob, RideStatus, BookingStatus
from app.schemas import RatingCreateRequest, RatingResponse
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/v1/ratings", tags=["Ratings"])


@router.post("", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
def submit_rating(
    req: RatingCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Submit a post-completion rating (1-5 stars) and optional review comment:
    - For completed rides: Rider rates Driver, or Driver rates Rider.
    - For completed bookings: Business rates Owner, or Owner rates Business.
    """
    if not req.ride_id and not req.booking_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Must provide either 'ride_id' or 'booking_id'",
        )

    to_user_id = None

    if req.ride_id:
        ride = db.query(Ride).filter(Ride.id == req.ride_id).first()
        if not ride:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ride not found")
        if ride.status != RideStatus.COMPLETED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot rate a ride that is not completed (status: {ride.status.value})",
            )

        if current_user.id == ride.rider_id:
            to_user_id = ride.driver_id
        elif current_user.id == ride.driver_id:
            to_user_id = ride.rider_id
        else:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You were not a participant in this ride")

        # Prevent duplicate ratings
        existing = (
            db.query(Rating)
            .filter(Rating.ride_id == ride.id, Rating.from_user == current_user.id)
            .first()
        )
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="You have already rated this ride")

    if req.booking_id:
        booking = db.query(Booking).filter(Booking.id == req.booking_id).first()
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
        if booking.status != BookingStatus.COMPLETED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot rate a booking that is not completed (status: {booking.status.value})",
            )

        job = db.query(RentalJob).filter(RentalJob.id == booking.job_id).first()
        quote = db.query(Quote).filter(Quote.id == booking.quote_id).first()

        if current_user.id == job.business_id:
            to_user_id = quote.owner_id
        elif current_user.id == quote.owner_id:
            to_user_id = job.business_id
        else:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You were not a participant in this booking")

        existing = (
            db.query(Rating)
            .filter(Rating.booking_id == booking.id, Rating.from_user == current_user.id)
            .first()
        )
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="You have already rated this booking")

    rating = Rating(
        from_user=current_user.id,
        to_user=to_user_id,
        ride_id=req.ride_id,
        booking_id=req.booking_id,
        score=req.score,
        comment=req.comment,
    )
    db.add(rating)
    db.commit()
    db.refresh(rating)

    return RatingResponse(
        id=rating.id,
        from_user=rating.from_user,
        to_user=rating.to_user,
        ride_id=rating.ride_id,
        booking_id=rating.booking_id,
        score=rating.score,
        comment=rating.comment,
        created_at=rating.created_at,
    )
