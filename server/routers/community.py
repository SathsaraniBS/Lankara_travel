"""Community reviews and stories. All numbers come from the database."""
import os
import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from jose import JWTError, jwt
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from auth import get_current_user
from database import get_db
from models import Review, Story, StoryLike, User
from schemas.community import CommunityStats, ReviewCreate, ReviewResponse, StoryResponse

router = APIRouter(prefix="/api/v1/community", tags=["Community & Reviews"])


def _person(user: User) -> dict:
    return {"id": user.id, "full_name": user.full_name or "Traveller",
            "country": user.location, "avatar_url": user.avatar_url}


def _review(review: Review, user: User) -> dict:
    return {"id": review.id, "rating": review.rating, "comment": review.comment,
            "location_name": review.location_name, "image_url": review.image_url,
            "created_at": review.created_at, "user": _person(user)}


def _viewer_id(request: Request) -> Optional[uuid.UUID]:
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    try:
        payload = jwt.decode(token, os.getenv("SECRET_KEY"), algorithms=[os.getenv("ALGORITHM", "HS256")])
        if payload.get("type") == "password_reset":
            return None
        return uuid.UUID(payload["sub"])
    except (JWTError, KeyError, ValueError):
        return None


@router.get("/stats", response_model=CommunityStats)
async def stats(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Review.rating, func.count()).group_by(Review.rating))).all()
    counts = {rating: count for rating, count in rows}
    total = sum(counts.values())
    stories_count = await db.scalar(select(func.count()).select_from(Story))
    users = await db.scalar(select(func.count()).select_from(User))
    return {
        "total_travellers": users,
        "average_rating": round(sum(r * c for r, c in counts.items()) / total, 1) if total else 0,
        "total_reviews": total,
        "total_photos_stories": stories_count,
        "active_members": users,
        "breakdown": [{"stars": s, "count": counts.get(s, 0),
                       "percentage": f"{round(counts.get(s, 0) * 100 / total) if total else 0}%"}
                      for s in range(5, 0, -1)],
    }


@router.get("/reviews", response_model=List[ReviewResponse])
async def reviews(limit: int = Query(6, ge=1, le=50), offset: int = Query(0, ge=0),
                  db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Review).options(selectinload(Review.user))
                              .order_by(Review.created_at.desc()).offset(offset).limit(limit))
    return [_review(r, r.user) for r in result.scalars()]


@router.post("/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(data: ReviewCreate, user: User = Depends(get_current_user),
                        db: AsyncSession = Depends(get_db)):
    comment = data.comment.strip()
    location = (data.location_name or "").strip() or None
    image = (data.image_url or "").strip() or None
    if not comment or len(comment) > 2000:
        raise HTTPException(422, "Comment must be 1 to 2000 characters")
    if location and len(location) > 100:
        raise HTTPException(422, "Location is too long")
    if image and (not image.startswith("https://") or len(image) > 255):
        raise HTTPException(422, "Image must be a short https:// link")
    review = Review(user_id=user.id, rating=data.rating, comment=comment,
                    location_name=location, image_url=image)
    db.add(review)
    await db.commit()
    await db.refresh(review)
    return _review(review, user)


@router.get("/stories", response_model=List[StoryResponse])
async def stories(request: Request, limit: int = Query(4, ge=1, le=50), offset: int = Query(0, ge=0),
                  db: AsyncSession = Depends(get_db)):
    rows = list((await db.execute(select(Story).options(selectinload(Story.author))
                                  .order_by(Story.created_at.desc()).offset(offset).limit(limit))).scalars())
    liked = set()
    viewer = _viewer_id(request)
    if viewer:
        liked = set((await db.execute(select(StoryLike.story_id).where(StoryLike.user_id == viewer))).scalars())
    return [{"id": s.id, "title": s.title, "excerpt": s.excerpt, "category": s.category,
             "cover_image_url": s.cover_image_url, "likes_count": s.likes_count or 0,
             "comments_count": s.comments_count or 0, "created_at": s.created_at,
             "author": _person(s.author), "is_liked_by_me": s.id in liked} for s in rows]


@router.post("/stories/{story_id}/like")
async def toggle_like(story_id: uuid.UUID, user: User = Depends(get_current_user),
                      db: AsyncSession = Depends(get_db)):
    # Row lock keeps the counter correct when likes arrive together
    story = await db.get(Story, story_id, with_for_update=True)
    if story is None:
        raise HTTPException(404, "Story not found")
    like = await db.scalar(select(StoryLike).where(StoryLike.story_id == story_id, StoryLike.user_id == user.id))
    if like:
        await db.delete(like)
    else:
        db.add(StoryLike(story_id=story_id, user_id=user.id))
    story.likes_count = max(0, (story.likes_count or 0) + (-1 if like else 1))
    await db.commit()
    return {"liked": like is None, "likes_count": story.likes_count}
