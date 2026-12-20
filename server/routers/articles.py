from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.article import Article, ArticleDay, NewsletterSubscriber

articles_router = APIRouter(prefix="/api/articles", tags=["Articles"])


# ============================================================
# Pydantic Schemas
# ============================================================
class ArticleDayResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    day_number: int
    title: str
    duration_label: Optional[str] = None
    category_label: Optional[str] = None
    description: str
    highlights: List[str] = Field(default_factory=list)
    gallery: List[dict] = Field(default_factory=list)


class ArticleSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    category: str
    title: str
    subtitle: Optional[str] = None
    hero_image: str
    author_name: str
    read_time: str
    views_count: int


class ArticleDetailResponse(ArticleSummaryResponse):
    intro: Optional[str] = None
    featured_image: Optional[str] = None
    featured_location: Optional[str] = None
    author_role: str
    author_bio: Optional[str] = None
    author_avatar: Optional[str] = None
    published_label: Optional[str] = None
    days: List[ArticleDayResponse] = Field(default_factory=list)


class NewsletterSubscribeRequest(BaseModel):
    email: EmailStr


# ============================================================
# Routes
# ============================================================
@articles_router.get("", response_model=List[ArticleSummaryResponse])
@articles_router.get("/", response_model=List[ArticleSummaryResponse])
async def list_articles(
    category: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Article).where(Article.is_published.is_(True))
    if category and category.strip():
        stmt = stmt.where(Article.category.ilike(category.strip()))

    result = await db.execute(
        stmt.order_by(Article.created_at.desc()).limit(limit)
    )
    return result.scalars().all()


@articles_router.get("/featured", response_model=ArticleDetailResponse)
async def get_featured_article(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Article)
        .options(selectinload(Article.days))
        .where(Article.is_published.is_(True), Article.is_featured.is_(True))
        .order_by(Article.created_at.desc())
    )
    article = result.scalars().first()
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No featured article found",
        )

    article.views_count += 1
    await db.commit()
    await db.refresh(article)
    return article


@articles_router.get("/{slug}", response_model=ArticleDetailResponse)
async def get_article_by_slug(slug: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Article)
        .options(selectinload(Article.days))
        .where(Article.slug == slug, Article.is_published.is_(True))
    )
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Article not found",
        )

    article.views_count += 1
    await db.commit()
    await db.refresh(article)
    return article


@articles_router.post("/newsletter", status_code=status.HTTP_201_CREATED)
async def subscribe_newsletter(
    payload: NewsletterSubscribeRequest,
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(
        select(NewsletterSubscriber).where(NewsletterSubscriber.email == payload.email)
    )
    subscriber = existing.scalar_one_or_none()

    if subscriber:
        subscriber.is_active = True
        await db.commit()
        return {"status": "subscribed", "message": "You are already subscribed."}

    new_sub = NewsletterSubscriber(email=payload.email)
    db.add(new_sub)
    await db.commit()
    return {"status": "subscribed", "message": "Subscribed to travel updates."}