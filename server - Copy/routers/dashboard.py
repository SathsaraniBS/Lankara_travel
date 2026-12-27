from datetime import date
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from auth import get_current_user
from database import get_db
from models.booking import Booking, BookingStatus
from models.user import User

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


# ============================================================
# Pydantic Schemas (match DashboardPage expectations)
# ============================================================
class DashboardStats(BaseModel):
    total_bookings: int
    wishlist_count: int
    upcoming_trips: int
    travel_points: int


class TripItem(BaseModel):
    title: str
    location: str
    date: str
    days: str
    type: str
    guests: str
    image: str


class DestinationItem(BaseModel):
    id: str
    name: str
    province: str
    image: str


class ActivityItem(BaseModel):
    id: str
    title: str
    subtitle: str
    date: str


class TipItem(BaseModel):
    id: str
    title: str
    description: str
    image: str


class DashboardResponse(BaseModel):
    full_name: str
    email: str
    role: str
    avatar_url: str
    stats: DashboardStats
    upcoming_trip: Optional[TripItem] = None
    popular_destinations: List[DestinationItem] = []
    recent_activities: List[ActivityItem] = []
    travel_tips: List[TipItem] = []


# ============================================================
# Helpers
# ============================================================
def _format_trip_from_booking(booking: Booking) -> TripItem:
    hotel = getattr(booking, "hotel", None)
    flight = getattr(booking, "flight", None)

    if hotel is not None:
        title = getattr(hotel, "title", None) or getattr(hotel, "name", None) or "Hotel Stay"
        location = getattr(hotel, "location", None) or getattr(hotel, "city", None) or "Sri Lanka"
        trip_type = getattr(hotel, "hotel_type", None) or "Hotel"
        image = getattr(hotel, "main_image", None) or "/images/sigiriya.jpg"
    elif flight is not None:
        dep = getattr(flight, "departure_city", "")
        arr = getattr(flight, "destination_city", "")
        title = f"{dep} → {arr}".strip(" →") or "Flight Booking"
        location = arr or "Sri Lanka"
        trip_type = "Flight"
        image = "/images/colombo.jpg"
    else:
        title = "Trip Booking"
        location = "Sri Lanka"
        trip_type = "Trip"
        image = "/images/sigiriya.jpg"

    check_in = getattr(booking, "check_in", None)
    check_out = getattr(booking, "check_out", None)

    if check_in and check_out:
        date_str = f"{check_in.isoformat()} - {check_out.isoformat()}"
        days_count = max((check_out - check_in).days, 1)
        days_str = f"{days_count} {'day' if days_count == 1 else 'days'}"
    elif check_in:
        date_str = check_in.isoformat()
        days_str = ""
    else:
        created = getattr(booking, "created_at", None)
        date_str = created.strftime("%Y-%m-%d") if created else "Scheduled"
        days_str = ""

    passengers = getattr(booking, "passengers", None) or 1
    rooms = getattr(booking, "rooms", None)
    guests_str = f"{passengers} {'guest' if passengers == 1 else 'guests'}"
    if rooms:
        guests_str = f"{guests_str}, {rooms} {'room' if rooms == 1 else 'rooms'}"

    return TripItem(
        title=title,
        location=location,
        date=date_str,
        days=days_str,
        type=trip_type,
        guests=guests_str,
        image=image,
    )


async def _load_popular_destinations(db: AsyncSession) -> List[DestinationItem]:
    """Query destinations dynamically if FlightDestination or Destination models exist."""
    try:
        from models.flight_destination import FlightDestination

        result = await db.execute(
            select(FlightDestination)
            .where(FlightDestination.is_popular.is_(True))
            .limit(4)
        )
        rows = result.scalars().all()
        if rows:
            return [
                DestinationItem(
                    id=str(r.id),
                    name=r.name,
                    province=r.country,
                    image=r.image_url or "/images/colombo.jpg",
                )
                for r in rows
            ]
    except Exception:
        pass
    return []


async def _load_travel_tips(db: AsyncSession) -> List[TipItem]:
    """Query published articles if Article model exists."""
    try:
        from models.article import Article

        result = await db.execute(
            select(Article)
            .where(Article.is_published.is_(True))
            .order_by(Article.created_at.desc())
            .limit(3)
        )
        rows = result.scalars().all()
        if rows:
            return [
                TipItem(
                    id=str(a.id),
                    title=a.title,
                    description=a.read_time or (a.subtitle or ""),
                    image=a.hero_image or "/images/sigiriya.jpg",
                )
                for a in rows
            ]
    except Exception:
        pass
    return []


# ============================================================
# Routes
# ============================================================
@router.get("", response_model=DashboardResponse)
@router.get("/", response_model=DashboardResponse)
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Booking)
        .options(selectinload(Booking.hotel), selectinload(Booking.flight))
        .where(Booking.user_id == current_user.id)
        .order_by(Booking.created_at.desc())
    )
    result = await db.execute(stmt)
    bookings: List[Booking] = list(result.scalars().all())

    active_bookings = [b for b in bookings if b.status != BookingStatus.cancelled]
    total_bookings = len(active_bookings)

    today = date.today()
    upcoming_candidates = [
        b
        for b in active_bookings
        if getattr(b, "check_in", None) is not None and b.check_in >= today
    ]
    upcoming_candidates.sort(key=lambda b: b.check_in)

    upcoming_trip = (
        _format_trip_from_booking(upcoming_candidates[0])
        if upcoming_candidates
        else None
    )

    # Points derived from confirmed/completed booking amounts (1 pt per 100 currency units)
    total_spent = sum(
        float(getattr(b, "total_amount", 0.0) or 0.0)
        for b in bookings
        if b.status in (BookingStatus.confirmed, BookingStatus.pending)
    )
    travel_points = int(total_spent // 100)

    recent_activities = [
        ActivityItem(
            id=str(b.id),
            title=f"Booking {b.status.value if hasattr(b.status, 'value') else b.status}",
            subtitle=_format_trip_from_booking(b).title,
            date=b.created_at.strftime("%Y-%m-%d") if getattr(b, "created_at", None) else "",
        )
        for b in bookings[:5]
    ]

    popular_destinations, travel_tips = await _load_popular_destinations(db), await _load_travel_tips(db)

    role = getattr(current_user, "role", None) or ("Admin" if current_user.is_admin else "Traveler")
    avatar_url = getattr(current_user, "avatar_url", None) or "/images/colombo.jpg"

    return DashboardResponse(
        full_name=current_user.full_name or "Traveler",
        email=current_user.email,
        role=role,
        avatar_url=avatar_url,
        stats=DashboardStats(
            total_bookings=total_bookings,
            wishlist_count=0,
            upcoming_trips=len(upcoming_candidates),
            travel_points=travel_points,
        ),
        upcoming_trip=upcoming_trip,
        popular_destinations=popular_destinations,
        recent_activities=recent_activities,
        travel_tips=travel_tips,
    )