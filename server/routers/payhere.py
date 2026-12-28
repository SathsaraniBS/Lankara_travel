"""PayHere sandbox checkout. The merchant secret never leaves the server."""
import hashlib
import hmac
import logging
import os
import uuid

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, Form, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_user
from database import get_db
from models import Booking, BookingStatus, Payment, PaymentStatus, User

load_dotenv()
logger = logging.getLogger(__name__)

MERCHANT_ID = os.getenv("PAYHERE_MERCHANT_ID", "")
MERCHANT_SECRET = os.getenv("PAYHERE_MERCHANT_SECRET", "")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000").rstrip("/")
# Must be a public URL, otherwise PayHere cannot reach this server
NOTIFY_BASE = os.getenv("PAYHERE_NOTIFY_BASE", "http://localhost:8000").rstrip("/")
CHECKOUT_URL = "https://sandbox.payhere.lk/pay/checkout"

router = APIRouter(prefix="/api/v1/payments/payhere", tags=["PayHere"])


def md5_upper(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest().upper()


class StartPayment(BaseModel):
    booking_id: uuid.UUID


@router.post("/start")
async def start(data: StartPayment, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if not MERCHANT_ID or not MERCHANT_SECRET:
        raise HTTPException(503, "Payments are not configured")
    booking = await db.get(Booking, data.booking_id)
    if booking is None or booking.user_id != user.id:
        raise HTTPException(404, "Booking not found")
    if booking.status != BookingStatus.pending or booking.total_amount <= 0:
        raise HTTPException(400, "This booking cannot be paid")

    order_id = str(booking.id)
    amount = f"{booking.total_amount:.2f}"  # always from the database
    name = (booking.traveler_name or user.full_name or "Guest Traveller").split(maxsplit=1)
    return {
        "action": CHECKOUT_URL,
        "fields": {
            "merchant_id": MERCHANT_ID,
            "return_url": f"{FRONTEND_URL}/checkout/confirmation?ref={order_id}",
            "cancel_url": f"{FRONTEND_URL}/bookings",
            "notify_url": f"{NOTIFY_BASE}/api/v1/payments/payhere/notify",
            "order_id": order_id,
            "items": f"Lankara Travels booking {order_id[:8].upper()}",
            "currency": "LKR",
            "amount": amount,
            "first_name": name[0] if name else "Guest",
            "last_name": name[1] if len(name) > 1 else "Traveller",
            "email": booking.traveler_email or user.email,
            # Sandbox placeholders: collect real values before going live
            "phone": booking.traveler_phone or user.phone_number or "0000000000",
            "address": "Not provided",
            "city": "Colombo",
            "country": "Sri Lanka",
            "hash": md5_upper(MERCHANT_ID + order_id + amount + "LKR" + md5_upper(MERCHANT_SECRET)),
        },
    }


@router.post("/notify")
async def notify(
    merchant_id: str = Form(...),
    order_id: str = Form(...),
    payhere_amount: str = Form(...),
    payhere_currency: str = Form(...),
    status_code: str = Form(...),
    md5sig: str = Form(...),
    payment_id: str = Form(""),
    db: AsyncSession = Depends(get_db),
):
    expected = md5_upper(
        merchant_id + order_id + payhere_amount + payhere_currency + status_code + md5_upper(MERCHANT_SECRET)
    )
    if not MERCHANT_SECRET or merchant_id != MERCHANT_ID or not hmac.compare_digest(expected.encode(), md5sig.encode()):
        raise HTTPException(400, "Invalid signature")

    try:
        booking_id = uuid.UUID(order_id)
    except ValueError:
        raise HTTPException(400, "Invalid order")
    booking = (await db.execute(select(Booking).where(Booking.id == booking_id).with_for_update())).scalar_one_or_none()
    if booking is None:
        raise HTTPException(404, "Booking not found")
    if payhere_currency != "LKR" or payhere_amount != f"{booking.total_amount:.2f}":
        logger.error("PayHere amount mismatch for booking %s", booking_id)
        raise HTTPException(400, "Amount mismatch")

    payment = (await db.execute(select(Payment).where(Payment.booking_id == booking_id))).scalar_one_or_none()
    if payment is None:
        payment = Payment(booking_id=booking_id, amount=booking.total_amount, currency="lkr",
                          status=PaymentStatus.pending)
        db.add(payment)
    if payment.status == PaymentStatus.succeeded:
        return {"received": True}  # repeated notification

    if status_code == "2":
        payment.status = PaymentStatus.succeeded
        # existing column, reused for the PayHere payment id
        payment.stripe_payment_intent_id = f"payhere:{payment_id}"
        if booking.status == BookingStatus.pending:
            booking.status = BookingStatus.confirmed
        else:
            logger.warning("Paid booking %s is %s: check for refund", booking_id, booking.status.value)
    elif status_code in ("-1", "-2"):
        payment.status = PaymentStatus.failed
    await db.commit()
    return {"received": True}
