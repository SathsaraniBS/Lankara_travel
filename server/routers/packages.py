from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_admin_user
from database import get_db
from models.holiday_package import HolidayPackage

packages_router = APIRouter(prefix="/api/packages", tags=["Holiday Packages"])


# ============================================================
# Pydantic Schemas
# ============================================================
class PackageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    title: str
    destination: str
    duration_days: int
    badge: Optional[str] = None
    category: str
    image_url: str
    description: str
    price_per_person: float
    includes_hotel: bool
    includes_transfers: bool


class PackageCreate(BaseModel):
    slug: str
    title: str
    destination: str
    duration_days: int = 5
    badge: Optional[str] = "Popular"
    category: str
    image_url: str = "/images/unawatuna.jpg"
    description: str = ""
    price_per_person: float
    includes_hotel: bool = True
    includes_transfers: bool = True


# ============================================================
# Routes
# ============================================================
@packages_router.get("", response_model=List[PackageResponse])
@packages_router.get("/", response_model=List[PackageResponse])
async def list_packages(
    destination: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    duration: Optional[str] = Query(None),
    budget: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(HolidayPackage).where(HolidayPackage.is_active.is_(True))

    if destination and destination.strip():
        pattern = f"%{destination.strip()}%"
        stmt = stmt.where(
            HolidayPackage.destination.ilike(pattern)
            | HolidayPackage.title.ilike(pattern)
        )

    if category and category.strip() and category.lower() != "all":
        stmt = stmt.where(HolidayPackage.category.ilike(category.strip()))

    if duration == "1 - 3 Days":
        stmt = stmt.where(HolidayPackage.duration_days.between(1, 3))
    elif duration == "4 - 7 Days":
        stmt = stmt.where(HolidayPackage.duration_days.between(4, 7))
    elif duration == "8+ Days":
        stmt = stmt.where(HolidayPackage.duration_days >= 8)

    if budget == "Under $800":
        stmt = stmt.where(HolidayPackage.price_per_person < 800)
    elif budget == "$800 - $1,200":
        stmt = stmt.where(HolidayPackage.price_per_person.between(800, 1200))
    elif budget == "$1,200+":
        stmt = stmt.where(HolidayPackage.price_per_person > 1200)

    result = await db.execute(stmt.order_by(HolidayPackage.created_at.desc()))
    return result.scalars().all()


@packages_router.get("/{package_id}", response_model=PackageResponse)
async def get_package(package_id: str, db: AsyncSession = Depends(get_db)):
    pkg = None
    try:
        uid = uuid.UUID(package_id)
        res = await db.execute(
            select(HolidayPackage).where(
                HolidayPackage.id == uid, HolidayPackage.is_active.is_(True)
            )
        )
        pkg = res.scalar_one_or_none()
    except ValueError:
        res = await db.execute(
            select(HolidayPackage).where(
                HolidayPackage.slug == package_id, HolidayPackage.is_active.is_(True)
            )
        )
        pkg = res.scalar_one_or_none()

    if not pkg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Holiday package not found",
        )
    return pkg


@packages_router.post("", dependencies=[Depends(get_current_admin_user)], response_model=PackageResponse, status_code=status.HTTP_201_CREATED)
@packages_router.post("/", dependencies=[Depends(get_current_admin_user)], response_model=PackageResponse, status_code=status.HTTP_201_CREATED)
async def create_package(payload: PackageCreate, db: AsyncSession = Depends(get_db)):
    pkg = HolidayPackage(**payload.model_dump())
    db.add(pkg)
    await db.commit()
    await db.refresh(pkg)
    return pkg
