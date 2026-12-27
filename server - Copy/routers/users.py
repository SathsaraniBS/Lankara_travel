from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.user import User
from models.booking import Booking
from auth import get_current_user, UserResponse

router = APIRouter(prefix="/api/v1/users", tags=["Users"])


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


@router.get("/me")
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Booking)
        .where(Booking.user_id == current_user.id)
        .order_by(Booking.created_at.desc())
    )
    bookings = result.scalars().all()

    return {
        "status": "success",
        "user": UserResponse.model_validate(current_user),
        "bookings": [
            {
                "id": str(b.id),
                "flight_id": str(b.flight_id) if b.flight_id else None,
                "hotel_id": str(b.hotel_id) if b.hotel_id else None,
                "check_in": b.check_in.isoformat() if b.check_in else None,
                "check_out": b.check_out.isoformat() if b.check_out else None,
                "status": b.status.value if hasattr(b.status, "value") else str(b.status),
                "amount": float(b.total_amount),
                "created_at": b.created_at.isoformat() if b.created_at else None,
            }
            for b in bookings
        ],
    }


@router.put("/me")
@router.patch("/me")
async def update_user_profile(
    profile_data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if profile_data.full_name is not None:
        current_user.full_name = profile_data.full_name
    phone = profile_data.phone_number if profile_data.phone_number is not None else profile_data.phone
    if phone is not None:
        current_user.phone_number = phone
    if profile_data.location is not None:
        current_user.location = profile_data.location
    if profile_data.bio is not None:
        current_user.bio = profile_data.bio
    if profile_data.avatar_url is not None:
        current_user.avatar_url = profile_data.avatar_url

    await db.commit()
    await db.refresh(current_user)

    return {
        "status": "success",
        "message": "Profile updated successfully",
        "user": UserResponse.model_validate(current_user),
    }