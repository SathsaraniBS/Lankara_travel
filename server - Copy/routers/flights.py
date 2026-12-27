from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.flight import Flight
from models.flight_destination import FlightDestination

router = APIRouter(prefix="/api/flights", tags=["Flights"])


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


@router.get("/destinations", response_model=List[DestinationResponse])
async def get_popular_flight_destinations(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(FlightDestination)
        .where(FlightDestination.is_popular.is_(True))
        .order_by(FlightDestination.price_lkr.asc())
    )
    return result.scalars().all()


@router.get("/search", response_model=List[FlightResponse])
async def search_flights(
    origin: Optional[str] = Query(None),
    destination: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Flight)

    if origin and origin.strip():
        stmt = stmt.where(Flight.departure_city.ilike(f"%{origin.strip()}%"))

    if destination and destination.strip() and destination.lower() != "any destination":
        stmt = stmt.where(Flight.destination_city.ilike(f"%{destination.strip()}%"))

    result = await db.execute(stmt.order_by(Flight.price.asc()))
    return result.scalars().all()