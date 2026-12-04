from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Payment, Booking, Ride, UserRole, PaymentStatus
from app.schemas import PaymentInitiateRequest, PaymentResponse
from app.core.dependencies import get_current_user
from app.services import payment_service

router = APIRouter(prefix="/api/v1/payments", tags=["Payments"])


def serialize_payment(p: Payment) -> PaymentResponse:
    return PaymentResponse(
        id=p.id,
        booking_id=p.booking_id,
        ride_id=p.ride_id,
        amount=float(p.amount),
        type=p.type,
        method=p.method,
        status=p.status,
        platform_fee=float(p.platform_fee),
        payout_amount=float(p.payout_amount),
        checkout_token=p.checkout_token,
        created_at=p.created_at,
    )


@router.post("/initiate", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def initiate_payment(
    req: PaymentInitiateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Initiate a simulated payment for a ride fare or rental booking advance/balance.
    Returns simulated checkout token to display in the checkout UI.
    """
    if not req.booking_id and not req.ride_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Must provide either 'booking_id' or 'ride_id'",
        )

    # Verify authorization
    if req.ride_id:
        ride = db.query(Ride).filter(Ride.id == req.ride_id).first()
        if not ride:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ride not found")
        if ride.rider_id != current_user.id and current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden")

    if req.booking_id:
        booking = db.query(Booking).filter(Booking.id == req.booking_id).first()
        if not booking:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")

    payment = payment_service.initiate_payment(
        db=db,
        amount=req.amount,
        payment_type=req.type,
        booking_id=req.booking_id,
        ride_id=req.ride_id,
    )
    return serialize_payment(payment)


@router.post("/{payment_id}/confirm", response_model=PaymentResponse)
def confirm_payment(
    payment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Simulate successful checkout completion by the payer."""
    try:
        payment = payment_service.confirm_payment(db, payment_id)
        return serialize_payment(payment)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{payment_id}/fail", response_model=PaymentResponse)
def fail_payment(
    payment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Simulate checkout cancellation or card decline."""
    try:
        payment = payment_service.fail_payment(db, payment_id)
        return serialize_payment(payment)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(
    payment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Read current payment status and financial settlement breakdown."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment record not found")
    return serialize_payment(payment)
