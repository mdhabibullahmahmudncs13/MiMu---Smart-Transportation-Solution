import secrets
from decimal import Decimal
from typing import Optional
from sqlalchemy.orm import Session
from app.config import settings
from app.models import Payment, PaymentStatus, PaymentType


def generate_checkout_token() -> str:
    """Generate simulated checkout session token."""
    return f"fake_tok_{secrets.token_urlsafe(20)}"


def initiate_payment(
    db: Session,
    amount: float,
    payment_type: PaymentType,
    booking_id: Optional[int] = None,
    ride_id: Optional[int] = None,
) -> Payment:
    """Create a new payment in 'pending' status with checkout token."""
    payment = Payment(
        booking_id=booking_id,
        ride_id=ride_id,
        amount=Decimal(str(round(amount, 2))),
        type=payment_type,
        method="simulated",
        status=PaymentStatus.PENDING,
        platform_fee=Decimal("0.00"),
        payout_amount=Decimal("0.00"),
        checkout_token=generate_checkout_token(),
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def confirm_payment(db: Session, payment_id: int) -> Payment:
    """
    Simulate user completing checkout:
    - Ride fares are immediately released to driver minus platform fee.
    - Rental advances are held until the job starts.
    - Rental balances are immediately released to vehicle owner.
    """
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise ValueError("Payment record not found")

    if payment.status != PaymentStatus.PENDING:
        raise ValueError(f"Cannot confirm payment in status '{payment.status.value}'")

    if payment.type == PaymentType.RENTAL_ADVANCE:
        # Held until owner starts the job
        payment.status = PaymentStatus.HELD
    else:
        # Immediate release for ride fare or final rental balance
        commission = payment.amount * Decimal(str(settings.COMMISSION_RATE))
        payment.platform_fee = Decimal(str(round(commission, 2)))
        payment.payout_amount = Decimal(str(round(payment.amount - payment.platform_fee, 2)))
        payment.status = PaymentStatus.RELEASED

    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def release_held_payment(db: Session, booking_id: int) -> Optional[Payment]:
    """Release a held advance payment to the vehicle owner when job begins."""
    payment = (
        db.query(Payment)
        .filter(
            Payment.booking_id == booking_id,
            Payment.type == PaymentType.RENTAL_ADVANCE,
            Payment.status == PaymentStatus.HELD,
        )
        .first()
    )
    if not payment:
        return None

    commission = payment.amount * Decimal(str(settings.COMMISSION_RATE))
    payment.platform_fee = Decimal(str(round(commission, 2)))
    payment.payout_amount = Decimal(str(round(payment.amount - payment.platform_fee, 2)))
    payment.status = PaymentStatus.RELEASED

    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def fail_payment(db: Session, payment_id: int) -> Payment:
    """Mark a payment as failed (simulated payment failure test route)."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise ValueError("Payment record not found")

    payment.status = PaymentStatus.FAILED
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def refund_payment(db: Session, booking_id: int) -> Optional[Payment]:
    """Refund a held payment back to the business if a booking is cancelled."""
    payment = (
        db.query(Payment)
        .filter(
            Payment.booking_id == booking_id,
            Payment.status == PaymentStatus.HELD,
        )
        .first()
    )
    if not payment:
        return None

    payment.status = PaymentStatus.REFUNDED
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment
