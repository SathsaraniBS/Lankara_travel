from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.group_trip import GroupTrip, GroupTripTestimonial

group_trips_router = APIRouter(prefix="/api/group-trips", tags=["Group Trips"])


# ============================================================
# Pydantic Schemas
# ============================================================
class GroupTripResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    tag: str
    location: str
    duration: str
    trip_type: Optional[str] = None
    travel_period: Optional[str] = None
    group_size: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    price: float
    image: str


class TestimonialResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    quote: str
    name: str
    country: str
    rating: int
    avatar: str


# ============================================================
# Routes
# ============================================================
@group_trips_router.get("", response_model=List[GroupTripResponse])
@group_trips_router.get("/", response_model=List[GroupTripResponse])
async def list_group_trips(
    destination: Optional[str] = Query(None, description="Filter by location or title"),
    travel_period: Optional[str] = Query(None, description="e.g. oct, nov, dec"),
    group_size: Optional[str] = Query(None, description="e.g. small, medium, large"),
    trip_type: Optional[str] = Query(None, description="e.g. adventure, beach, wildlife, culture"),
    db: AsyncSession = Depends(get_db),
):
    """Returns real group trips from PostgreSQL with optional filters."""
    stmt = select(GroupTrip).where(GroupTrip.is_active.is_(True))

    if destination and destination.strip():
        q = f"%{destination.strip()}%"
        stmt = stmt.where(
            GroupTrip.location.ilike(q) | GroupTrip.title.ilike(q)
        )

    if travel_period and travel_period.strip():
        stmt = stmt.where(GroupTrip.travel_period.ilike(travel_period.strip()))

    if group_size and group_size.strip():
        stmt = stmt.where(GroupTrip.group_size.ilike(group_size.strip()))

    if trip_type and trip_type.strip():
        stmt = stmt.where(GroupTrip.trip_type.ilike(trip_type.strip()))

    result = await db.execute(stmt.order_by(GroupTrip.created_at.desc()))
    return result.scalars().all()


@group_trips_router.get("/testimonials", response_model=List[TestimonialResponse])
async def list_group_trip_testimonials(
    db: AsyncSession = Depends(get_db),
):
    """Returns featured group trip testimonials from PostgreSQL."""
    result = await db.execute(
        select(GroupTripTestimonial)
        .where(GroupTripTestimonial.is_featured.is_(True))
        .order_by(GroupTripTestimonial.created_at.desc())
    )
    return result.scalars().all()


@group_trips_router.get("/{trip_id}", response_model=GroupTripResponse)
async def get_group_trip(
    trip_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(GroupTrip).where(GroupTrip.id == trip_id, GroupTrip.is_active.is_(True))
    )
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group trip not found",
        )
    return trip