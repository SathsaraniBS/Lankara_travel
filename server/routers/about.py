from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_admin_user
from database import get_db
from models.about import AboutFeature, TeamMember

about_router = APIRouter(prefix="/api/about", tags=["About Us"])


# ============================================================
# Pydantic Schemas
# ============================================================
class TeamMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    role: str
    quote: str
    image_url: str
    website_url: Optional[str] = None
    social_url: Optional[str] = None
    sort_order: int


class TeamMemberCreate(BaseModel):
    name: str
    role: str
    quote: str = ""
    image_url: str = "/images/colombo.jpg"
    website_url: Optional[str] = None
    social_url: Optional[str] = None
    sort_order: int = 0


class AboutFeatureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    icon_key: str
    title: str
    description: str
    sort_order: int


class AboutFeatureCreate(BaseModel):
    icon_key: str = "compass"
    title: str
    description: str = ""
    sort_order: int = 0


class AboutOverviewResponse(BaseModel):
    team_members: List[TeamMemberResponse]
    features: List[AboutFeatureResponse]


# ============================================================
# Routes
# ============================================================
@about_router.get("", response_model=AboutOverviewResponse)
@about_router.get("/", response_model=AboutOverviewResponse)
async def get_about_overview(db: AsyncSession = Depends(get_db)):
    team_res = await db.execute(
        select(TeamMember)
        .where(TeamMember.is_active.is_(True))
        .order_by(TeamMember.sort_order.asc(), TeamMember.created_at.asc())
    )
    feat_res = await db.execute(
        select(AboutFeature)
        .where(AboutFeature.is_active.is_(True))
        .order_by(AboutFeature.sort_order.asc(), AboutFeature.created_at.asc())
    )
    return AboutOverviewResponse(
        team_members=list(team_res.scalars().all()),
        features=list(feat_res.scalars().all()),
    )


@about_router.get("/team", response_model=List[TeamMemberResponse])
async def list_team_members(db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(TeamMember)
        .where(TeamMember.is_active.is_(True))
        .order_by(TeamMember.sort_order.asc(), TeamMember.created_at.asc())
    )
    return list(res.scalars().all())


@about_router.post("/team", dependencies=[Depends(get_current_admin_user)], response_model=TeamMemberResponse, status_code=status.HTTP_201_CREATED)
async def create_team_member(payload: TeamMemberCreate, db: AsyncSession = Depends(get_db)):
    member = TeamMember(**payload.model_dump())
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


@about_router.get("/features", response_model=List[AboutFeatureResponse])
async def list_about_features(db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(AboutFeature)
        .where(AboutFeature.is_active.is_(True))
        .order_by(AboutFeature.sort_order.asc(), AboutFeature.created_at.asc())
    )
    return list(res.scalars().all())


@about_router.post("/features", dependencies=[Depends(get_current_admin_user)], response_model=AboutFeatureResponse, status_code=status.HTTP_201_CREATED)
async def create_about_feature(payload: AboutFeatureCreate, db: AsyncSession = Depends(get_db)):
    feat = AboutFeature(**payload.model_dump())
    db.add(feat)
    await db.commit()
    await db.refresh(feat)
    return feat


@about_router.delete("/team/{member_id}", dependencies=[Depends(get_current_admin_user)], status_code=status.HTTP_204_NO_CONTENT)
async def delete_team_member(member_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(TeamMember).where(TeamMember.id == member_id))
    member = res.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team member not found")
    member.is_active = False
    await db.commit()
