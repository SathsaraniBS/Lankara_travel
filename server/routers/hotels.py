from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_admin_user
from database import get_db
from models.hotel import Hotel

router = APIRouter(prefix="/api/hotels", tags=["Hotels"])


# ============================================================
# Pydantic Schemas
# ============================================================
class HotelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: uuid.UUID
    badge: str
    categoryTag: str = Field(validation_alias="category_tag")
    title: str
    rating: float
    reviews_count: int
    location: str
    distance_from_colombo: str
    amenities: List[str] = Field(default_factory=list)
    description: str
    price_lkr: int
    rooms_available: int
    main_image: str
    gallery: List[str] = Field(default_factory=list)
    stars: int
    type: str = Field(validation_alias="hotel_type")


class HotelCreate(BaseModel):
    badge: str = "Popular"
    categoryTag: str = "Hotel"
    title: str
    rating: float = 4.5
    reviews_count: int = 0
    location: str
    distance_from_colombo: str = "Colombo"
    amenities: List[str] = Field(default_factory=list)
    description: str = ""
    price_lkr: int
    rooms_available: int = 10
    main_image: str = "/images/unawatuna.jpg"
    gallery: List[str] = Field(default_factory=list)
    stars: int = 4
    type: str = "Hotel"


# ============================================================
# Routes
# ============================================================
@router.get("", response_model=List[HotelResponse])
@router.get("/", response_model=List[HotelResponse])
async def list_hotels(
    destination: Optional[str] = Query(None),
    max_price: Optional[int] = Query(None, ge=0),
    stars: Optional[str] = Query(None, description="Comma-separated star ratings, e.g. 4,5"),
    hotel_type: Optional[str] = Query(None, alias="type"),
    facility: Optional[str] = Query(None),
    sort: Optional[str] = Query("Recommended"),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Hotel).where(Hotel.is_active.is_(True))

    if destination and destination.strip() and destination.lower() != "all destinations":
        pattern = f"%{destination.strip()}%"
        stmt = stmt.where(
            Hotel.location.ilike(pattern) | Hotel.title.ilike(pattern)
        )

    if max_price is not None:
        stmt = stmt.where(Hotel.price_lkr <= max_price)

    if stars and stars.strip():
        parsed_stars = [int(s.strip()) for s in stars.split(",") if s.strip().isdigit()]
        if parsed_stars:
            stmt = stmt.where(Hotel.stars.in_(parsed_stars))

    if hotel_type and hotel_type.strip():
        types = [t.strip() for t in hotel_type.split(",") if t.strip()]
        if types:
            stmt = stmt.where(Hotel.hotel_type.in_(types))

    result = await db.execute(stmt)
    hotels = result.scalars().all()

    if facility and facility.strip():
        wanted = {f.strip().lower() for f in facility.split(",") if f.strip()}
        hotels = [
            h for h in hotels
            if wanted.issubset({a.lower() for a in (h.amenities or [])})
        ]

    if sort == "PriceLowToHigh":
        hotels.sort(key=lambda h: h.price_lkr)
    elif sort == "PriceHighToLow":
        hotels.sort(key=lambda h: h.price_lkr, reverse=True)
    elif sort == "TopRated":
        hotels.sort(key=lambda h: h.rating, reverse=True)
    else:
        hotels.sort(key=lambda h: h.created_at, reverse=True)

    return hotels


@router.get("/{hotel_id}", response_model=HotelResponse)
async def get_hotel(hotel_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Hotel).where(Hotel.id == hotel_id, Hotel.is_active.is_(True))
    )
    hotel = result.scalar_one_or_none()
    if not hotel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hotel not found",
        )
    return hotel


@router.post("", dependencies=[Depends(get_current_admin_user)], response_model=HotelResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", dependencies=[Depends(get_current_admin_user)], response_model=HotelResponse, status_code=status.HTTP_201_CREATED)
async def create_hotel(payload: HotelCreate, db: AsyncSession = Depends(get_db)):
    hotel = Hotel(
        badge=payload.badge,
        category_tag=payload.categoryTag,
        title=payload.title,
        rating=payload.rating,
        reviews_count=payload.reviews_count,
        location=payload.location,
        distance_from_colombo=payload.distance_from_colombo,
        amenities=payload.amenities,
        description=payload.description,
        price_lkr=payload.price_lkr,
        rooms_available=payload.rooms_available,
        main_image=payload.main_image,
        gallery=payload.gallery or [payload.main_image],
        stars=payload.stars,
        hotel_type=payload.type,
    )
    db.add(hotel)
    await db.commit()
    await db.refresh(hotel)
    return hotel
