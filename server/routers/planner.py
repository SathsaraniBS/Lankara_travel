from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from auth import ALGORITHM, SECRET_KEY
from database import get_db
from models.planner import PlannerDistrict, TripPlan, TripPlanDay
from models.user import User

planner_v1_router = APIRouter(prefix="/api/v1/planner", tags=["Trip Planner"])
planner_api_router = APIRouter(prefix="/api/planner", tags=["Trip Planner"])

optional_oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


# ============================================================
# Pydantic Schemas
# ============================================================
class DistrictSpotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    name: str
    province: str
    image_url: str


class DayItineraryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    day: int
    date: str
    city: str
    image_url: str
    spots: List[str] = Field(default_factory=list)


class TripItineraryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    route_text: str
    date_range: str
    duration_text: str
    travelers_text: str
    tags: List[str] = Field(default_factory=list)
    estimated_cost_range: str
    days: List[DayItineraryResponse] = Field(default_factory=list)


class PlannerOverviewResponse(BaseModel):
    districts: List[DistrictSpotResponse] = Field(default_factory=list)
    itinerary: Optional[TripItineraryResponse] = None


class GeneratePlanRequest(BaseModel):
    destinationQuery: str = ""
    dateRange: str = "10 Apr 2026 - 16 Apr 2026"
    tripType: str = "All Types"
    travelersText: str = "2 Adults"


# ============================================================
# Helpers
# ============================================================
async def _get_optional_user(
    token: Optional[str] = Depends(optional_oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id or payload.get("type") == "password_reset":
            return None
        result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
        return result.scalar_one_or_none()
    except (JWTError, ValueError):
        return None


async def _build_overview(db: AsyncSession, user: Optional[User]) -> PlannerOverviewResponse:
    dist_res = await db.execute(
        select(PlannerDistrict)
        .where(PlannerDistrict.is_popular.is_(True))
        .order_by(PlannerDistrict.created_at.asc())
    )
    districts = list(dist_res.scalars().all())

    plan_stmt = (
        select(TripPlan)
        .options(selectinload(TripPlan.days))
        .where(TripPlan.is_active.is_(True))
    )
    if user is not None:
        plan_stmt = plan_stmt.where(TripPlan.user_id == user.id)
    else:
        # Anonymous visitors must never see another user's plan
        plan_stmt = plan_stmt.where(TripPlan.user_id.is_(None))
    plan_stmt = plan_stmt.order_by(TripPlan.created_at.desc())

    plan_res = await db.execute(plan_stmt)
    plan = plan_res.scalars().first()

    if plan is None and user is not None:
        fallback_res = await db.execute(
            select(TripPlan)
            .options(selectinload(TripPlan.days))
            .where(TripPlan.is_active.is_(True), TripPlan.user_id.is_(None))
            .order_by(TripPlan.created_at.desc())
        )
        plan = fallback_res.scalars().first()

    return PlannerOverviewResponse(
        districts=districts,
        itinerary=plan,
    )


# ============================================================
# Routes
# ============================================================
@planner_v1_router.get("/overview", response_model=PlannerOverviewResponse)
async def planner_overview(
    user: Optional[User] = Depends(_get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    return await _build_overview(db, user)


@planner_api_router.post(
    "/generate",
    response_model=TripItineraryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def generate_trip_plan(
    payload: GeneratePlanRequest,
    user: Optional[User] = Depends(_get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    focus = payload.destinationQuery.strip()
    cities = [focus, "Kandy", "Ella", "Galle"] if focus else ["Colombo", "Kandy", "Ella", "Galle"]
    # Deduplicate while preserving order
    unique_cities = list(dict.fromkeys([c for c in cities if c]))

    city_images = {
        "colombo": "/images/colombo.jpg",
        "kandy": "/images/Kandy.jpg",
        "ella": "/images/ella.jpg",
        "galle": "/images/unawatuna.jpg",
        "sigiriya": "/images/sigiriya.jpg",
    }

    plan = TripPlan(
        user_id=user.id if user else None,
        title=f"{unique_cities[0]} & Sri Lanka Trail" if focus else "Sri Lanka Adventure",
        route_text=" → ".join(unique_cities),
        date_range=payload.dateRange or "10 Apr 2026 - 16 Apr 2026",
        duration_text=f"{max(len(unique_cities), 1)} Days",
        travelers_text=payload.travelersText or "2 Adults",
        trip_type=payload.tripType,
        tags=[payload.tripType] if payload.tripType and payload.tripType != "All Types" else ["Culture", "Nature"],
        estimated_cost_range="LKR 180,000 - 220,000",
    )

    for idx, city in enumerate(unique_cities, start=1):
        key = city.lower()
        plan.days.append(
            TripPlanDay(
                day=idx,
                date=payload.dateRange.split("-")[0].strip() if "-" in payload.dateRange else payload.dateRange,
                city=city,
                image_url=city_images.get(key, "/images/sigiriya.jpg"),
                spots=[f"Explore {city} Highlights", f"Local Dining in {city}"],
            )
        )

    db.add(plan)
    await db.commit()

    result = await db.execute(
        select(TripPlan).options(selectinload(TripPlan.days)).where(TripPlan.id == plan.id)
    )
    saved = result.scalar_one_or_none()
    if not saved:
        raise HTTPException(status_code=500, detail="Failed to save generated trip plan")
    return saved
