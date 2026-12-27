from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_admin_user
from database import get_db
from models.adventure_trip import AdventureTrip

adventure_trips_router = APIRouter(
    prefix="/api/adventure-trips",
    tags=["Adventure Trips"],
)


# ============================================================
# Pydantic Schemas
# ============================================================
class AdventureTripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    category: str
    location: str
    price: float
    rating: float
    duration: str
    image: str


class AdventureTripCreate(BaseModel):
    title: str
    category: str
    location: str
    price: float
    rating: float = 4.8
    duration: str
    image: str = "/images/adventures_trips.jpg"


# ============================================================
# Routes
# ============================================================
@adventure_trips_router.get("", response_model=List[AdventureTripResponse])
@adventure_trips_router.get("/", response_model=List[AdventureTripResponse])
async def list_adventure_trips(
    category: Optional[str] = Query(None, description="e.g. water, hiking, wildlife"),
    q: Optional[str] = Query(None, description="Search title or location"),
    db: AsyncSession = Depends(get_db),
):
    """Returns active adventure trips from PostgreSQL with optional filtering."""
    stmt = select(AdventureTrip).where(AdventureTrip.is_active.is_(True))

    if category and category.strip() and category.lower() != "all":
        stmt = stmt.where(AdventureTrip.category.ilike(category.strip()))

    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            AdventureTrip.title.ilike(pattern) | AdventureTrip.location.ilike(pattern)
        )

    result = await db.execute(stmt.order_by(AdventureTrip.created_at.desc()))
    return result.scalars().all()


@adventure_trips_router.get("/{trip_id}", response_model=AdventureTripResponse)
async def get_adventure_trip(
    trip_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(AdventureTrip).where(
            AdventureTrip.id == trip_id,
            AdventureTrip.is_active.is_(True),
        )
    )
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Adventure trip not found",
        )
    return trip


@adventure_trips_router.post(
    "", dependencies=[Depends(get_current_admin_user)],
    response_model=AdventureTripResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_adventure_trip(
    payload: AdventureTripCreate,
    db: AsyncSession = Depends(get_db),
):
    new_trip = AdventureTrip(
        title=payload.title,
        category=payload.category,
        location=payload.location,
        price=payload.price,
        rating=payload.rating,
        duration=payload.duration,
        image=payload.image,
    )
    db.add(new_trip)
    await db.commit()
    await db.refresh(new_trip)
    return new_trip
