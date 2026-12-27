from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_admin_user
from database import get_db
from models.family_trip import FamilyTripDestination, FamilyTripTestimonial

family_trips_router = APIRouter(prefix="/api/family-trips", tags=["Family Trips"])


# ============================================================
# Pydantic Schemas
# ============================================================
class FamilyDestinationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    badge: str
    title: str
    location: str
    travel_period: Optional[str] = None
    family_size: Optional[str] = None
    trip_type: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    price: float
    image: str


class FamilyDestinationCreate(BaseModel):
    badge: str = "Family Friendly"
    title: str
    location: str
    travel_period: Optional[str] = None
    family_size: Optional[str] = None
    trip_type: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    price: float
    image: str = "/images/family-trip3.jpg"


class FamilyTestimonialResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    quote: str
    family: str
    location: str
    rating: int
    avatar: str


# ============================================================
# Routes
# ============================================================
@family_trips_router.get("", response_model=List[FamilyDestinationResponse])
@family_trips_router.get("/", response_model=List[FamilyDestinationResponse])
async def list_family_trips(
    destination: Optional[str] = Query(None, description="Filter by title or location"),
    travel_period: Optional[str] = Query(None, description="e.g. oct, nov, dec"),
    family_size: Optional[str] = Query(None, description="e.g. small, medium, large"),
    trip_type: Optional[str] = Query(None, description="e.g. beach, wildlife, culture, adventure"),
    db: AsyncSession = Depends(get_db),
):
    """Returns active family trip destinations from PostgreSQL with optional filters."""
    stmt = select(FamilyTripDestination).where(FamilyTripDestination.is_active.is_(True))

    if destination and destination.strip():
        pattern = f"%{destination.strip()}%"
        stmt = stmt.where(
            FamilyTripDestination.title.ilike(pattern)
            | FamilyTripDestination.location.ilike(pattern)
        )

    if travel_period and travel_period.strip():
        stmt = stmt.where(FamilyTripDestination.travel_period.ilike(travel_period.strip()))

    if family_size and family_size.strip():
        stmt = stmt.where(FamilyTripDestination.family_size.ilike(family_size.strip()))

    if trip_type and trip_type.strip():
        stmt = stmt.where(FamilyTripDestination.trip_type.ilike(trip_type.strip()))

    result = await db.execute(stmt.order_by(FamilyTripDestination.created_at.desc()))
    return result.scalars().all()


@family_trips_router.get("/testimonials", response_model=List[FamilyTestimonialResponse])
async def list_family_trip_testimonials(
    db: AsyncSession = Depends(get_db),
):
    """Returns featured family trip testimonials from PostgreSQL."""
    result = await db.execute(
        select(FamilyTripTestimonial)
        .where(FamilyTripTestimonial.is_featured.is_(True))
        .order_by(FamilyTripTestimonial.created_at.desc())
    )
    return result.scalars().all()


@family_trips_router.get("/{trip_id}", response_model=FamilyDestinationResponse)
async def get_family_trip(
    trip_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(FamilyTripDestination).where(
            FamilyTripDestination.id == trip_id,
            FamilyTripDestination.is_active.is_(True),
        )
    )
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Family trip destination not found",
        )
    return trip


@family_trips_router.post(
    "", dependencies=[Depends(get_current_admin_user)],
    response_model=FamilyDestinationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_family_trip(
    payload: FamilyDestinationCreate,
    db: AsyncSession = Depends(get_db),
):
    new_trip = FamilyTripDestination(
        badge=payload.badge,
        title=payload.title,
        location=payload.location,
        travel_period=payload.travel_period,
        family_size=payload.family_size,
        trip_type=payload.trip_type,
        tags=payload.tags,
        price=payload.price,
        image=payload.image,
    )
    db.add(new_trip)
    await db.commit()
    await db.refresh(new_trip)
    return new_trip
