from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_admin_user
from database import get_db
from models.culture import CulturalDestination, CulturalExperience

culture_router = APIRouter(prefix="/api/culture", tags=["Art & Culture"])


# ============================================================
# Pydantic Schemas
# ============================================================
class CulturalDestinationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    category_slug: str
    tag: str
    subtags: List[str] = Field(default_factory=list)
    rating: float
    reviews: str
    price: str
    image: str


class CulturalDestinationCreate(BaseModel):
    title: str
    category_slug: str = "heritage"
    tag: str = "Heritage Site"
    subtags: List[str] = Field(default_factory=list)
    rating: float = 4.8
    reviews: str = "1k"
    price: str = "From $40/day"
    image: str = "/images/sigiriya.jpg"


class CulturalExperienceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    category_slug: str
    location: str
    duration: str
    price: str
    image: str


class CulturalExperienceCreate(BaseModel):
    title: str
    category_slug: str = "culture"
    location: str
    duration: str = "Half day"
    price: str = "From $30"
    image: str = "/images/art&culture.jpg"


# ============================================================
# Routes
# ============================================================
@culture_router.get("/destinations", response_model=List[CulturalDestinationResponse])
async def list_cultural_destinations(
    category: Optional[str] = Query(None, description="e.g. temples, heritage, arts, festivals"),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(CulturalDestination).where(CulturalDestination.is_active.is_(True))
    if category and category.strip():
        stmt = stmt.where(CulturalDestination.category_slug.ilike(category.strip()))

    result = await db.execute(stmt.order_by(CulturalDestination.created_at.desc()))
    return result.scalars().all()


@culture_router.get("/experiences", response_model=List[CulturalExperienceResponse])
async def list_cultural_experiences(
    category: Optional[str] = Query(None, description="e.g. culture, arts, stories"),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(CulturalExperience).where(CulturalExperience.is_active.is_(True))
    if category and category.strip():
        stmt = stmt.where(CulturalExperience.category_slug.ilike(category.strip()))

    result = await db.execute(stmt.order_by(CulturalExperience.created_at.desc()))
    return result.scalars().all()


@culture_router.post(
    "/destinations", dependencies=[Depends(get_current_admin_user)],
    response_model=CulturalDestinationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_cultural_destination(
    payload: CulturalDestinationCreate,
    db: AsyncSession = Depends(get_db),
):
    item = CulturalDestination(
        title=payload.title,
        category_slug=payload.category_slug,
        tag=payload.tag,
        subtags=payload.subtags,
        rating=payload.rating,
        reviews=payload.reviews,
        price=payload.price,
        image=payload.image,
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@culture_router.post(
    "/experiences", dependencies=[Depends(get_current_admin_user)],
    response_model=CulturalExperienceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_cultural_experience(
    payload: CulturalExperienceCreate,
    db: AsyncSession = Depends(get_db),
):
    item = CulturalExperience(
        title=payload.title,
        category_slug=payload.category_slug,
        location=payload.location,
        duration=payload.duration,
        price=payload.price,
        image=payload.image,
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@culture_router.get("/destinations/{item_id}", response_model=CulturalDestinationResponse)
async def get_cultural_destination(item_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CulturalDestination).where(
            CulturalDestination.id == item_id,
            CulturalDestination.is_active.is_(True),
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cultural destination not found",
        )
    return item
