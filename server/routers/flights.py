from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.flight import Flight
from models.flight_destination import FlightDestination

router = APIRouter(prefix="/api/flights", tags=["Flights"])


# ============================================================
# Pydantic Schemas
# ============================================================
class DestinationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    name: str
    country: str
    price_lkr: int
    image_url: str


class FlightResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    airline: str
    flight_number: str
    departure_city: str
    destination_city: str
    price: float
    seats_available: int


# ============================================================
# Routes
# ============================================================
@router.get("/destinations", response_model=List[DestinationResponse])
async def get_popular_flight_destinations(
    db: AsyncSession = Depends(get_db),
):
    """Returns popular flight destinations for the Next.js /flights page."""
    result = await db.execute(
        select(FlightDestination)
        .where(FlightDestination.is_popular.is_(True))
        .order_by(FlightDestination.price_lkr.asc())
    )
    return result.scalars().all()


@router.get("/search", response_model=List[FlightResponse])
async def search_flights(
    origin: Optional[str] = Query(None, description="Departure city"),
    destination: Optional[str] = Query(None, description="Destination city"),
    db: AsyncSession = Depends(get_db),
):
    """Search real flights stored in PostgreSQL."""
    stmt = select(Flight)

    if origin and origin.strip():
        stmt = stmt.where(Flight.departure_city.ilike(f"%{origin.strip()}%"))

    if destination and destination.strip() and destination.lower() != "any destination":
        stmt = stmt.where(Flight.destination_city.ilike(f"%{destination.strip()}%"))

    result = await db.execute(stmt.order_by(Flight.price.asc()))
    return result.scalars().all()