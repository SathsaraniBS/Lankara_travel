from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_admin_user
from database import get_db
from models.explore_3d import Explore3DDestination, Explore3DRouteStop

explore_3d_router = APIRouter(prefix="/api/explore-3d", tags=["Explore 3D"])


# ============================================================
# Pydantic Schemas
# ============================================================
class Position3D(BaseModel):
    x: float
    y: float
    z: float


class Explore3DDestinationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    name: str
    province: str
    temp: str
    season: str
    elevation: str
    description: str
    highlights: List[str] = Field(default_factory=list)
    pos: Position3D
    color: int


class Explore3DDestinationCreate(BaseModel):
    slug: str
    name: str
    province: str
    temp: str = "28°C"
    season: str = "Year Round"
    elevation: str = "Coastal"
    description: str = ""
    highlights: List[str] = Field(default_factory=list)
    pos: Position3D
    color: int = 0x10B981


class Explore3DRouteStopResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    route_slug: str
    stop_order: int
    slug: str
    name: str
    subtitle: str
    time_to_next: str
    description: str
    image: str
    pos: Position3D
    color: int


class Explore3DRouteStopCreate(BaseModel):
    route_slug: str = "kandy-sigiriya"
    stop_order: int = 1
    slug: str
    name: str
    subtitle: str = ""
    time_to_next: str = ""
    description: str = ""
    image: str = "/images/Kandy.jpg"
    pos: Position3D
    color: int = 0x10B981


def _serialize_destination(row: Explore3DDestination) -> Explore3DDestinationResponse:
    return Explore3DDestinationResponse(
        id=row.id,
        slug=row.slug,
        name=row.name,
        province=row.province,
        temp=row.temp,
        season=row.season,
        elevation=row.elevation,
        description=row.description,
        highlights=row.highlights or [],
        pos=Position3D(x=row.pos_x, y=row.pos_y, z=row.pos_z),
        color=row.color_hex,
    )


def _serialize_stop(row: Explore3DRouteStop) -> Explore3DRouteStopResponse:
    return Explore3DRouteStopResponse(
        id=row.id,
        route_slug=row.route_slug,
        stop_order=row.stop_order,
        slug=row.slug,
        name=row.name,
        subtitle=row.subtitle,
        time_to_next=row.time_to_next,
        description=row.description,
        image=row.image,
        pos=Position3D(x=row.pos_x, y=row.pos_y, z=row.pos_z),
        color=row.color_hex,
    )


# ============================================================
# Routes
# ============================================================
@explore_3d_router.get("/destinations", response_model=List[Explore3DDestinationResponse])
async def list_3d_destinations(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Explore3DDestination)
        .where(Explore3DDestination.is_active.is_(True))
        .order_by(Explore3DDestination.created_at.asc())
    )
    return [_serialize_destination(r) for r in result.scalars().all()]


@explore_3d_router.get("/destinations/{slug}", response_model=Explore3DDestinationResponse)
async def get_3d_destination(slug: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Explore3DDestination).where(
            Explore3DDestination.slug == slug,
            Explore3DDestination.is_active.is_(True),
        )
    )
    row = result.scalar_one_or_none()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="3D destination not found",
        )
    return _serialize_destination(row)


@explore_3d_router.post(
    "/destinations", dependencies=[Depends(get_current_admin_user)],
    response_model=Explore3DDestinationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_3d_destination(
    payload: Explore3DDestinationCreate,
    db: AsyncSession = Depends(get_db),
):
    row = Explore3DDestination(
        slug=payload.slug,
        name=payload.name,
        province=payload.province,
        temp=payload.temp,
        season=payload.season,
        elevation=payload.elevation,
        description=payload.description,
        highlights=payload.highlights,
        pos_x=payload.pos.x,
        pos_y=payload.pos.y,
        pos_z=payload.pos.z,
        color_hex=payload.color,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return _serialize_destination(row)


@explore_3d_router.get("/routes/{route_slug}/stops", response_model=List[Explore3DRouteStopResponse])
async def list_3d_route_stops(
    route_slug: str = "kandy-sigiriya",
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Explore3DRouteStop)
        .where(
            Explore3DRouteStop.route_slug == route_slug,
            Explore3DRouteStop.is_active.is_(True),
        )
        .order_by(Explore3DRouteStop.stop_order.asc())
    )
    return [_serialize_stop(r) for r in result.scalars().all()]


@explore_3d_router.post(
    "/routes/stops", dependencies=[Depends(get_current_admin_user)],
    response_model=Explore3DRouteStopResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_3d_route_stop(
    payload: Explore3DRouteStopCreate,
    db: AsyncSession = Depends(get_db),
):
    row = Explore3DRouteStop(
        route_slug=payload.route_slug,
        stop_order=payload.stop_order,
        slug=payload.slug,
        name=payload.name,
        subtitle=payload.subtitle,
        time_to_next=payload.time_to_next,
        description=payload.description,
        image=payload.image,
        pos_x=payload.pos.x,
        pos_y=payload.pos.y,
        pos_z=payload.pos.z,
        color_hex=payload.color,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return _serialize_stop(row)
