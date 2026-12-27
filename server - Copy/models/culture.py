import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from database import Base


class CulturalDestination(Base):
    __tablename__ = "cultural_destinations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(200), nullable=False, index=True)
    category_slug = Column(String(50), nullable=False, index=True)  # temples, heritage, arts, festivals, culture, stories
    tag = Column(String(100), nullable=False, default="Heritage Site")
    subtags = Column(JSON, nullable=False, default=list)
    rating = Column(Float, nullable=False, default=4.8)
    reviews = Column(String(50), nullable=False, default="1k")
    price = Column(String(100), nullable=False, default="From $40/day")
    image = Column(String(500), nullable=False, default="/images/sigiriya.jpg")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class CulturalExperience(Base):
    __tablename__ = "cultural_experiences"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(200), nullable=False, index=True)
    category_slug = Column(String(50), nullable=False, index=True)
    location = Column(String(200), nullable=False)
    duration = Column(String(100), nullable=False, default="Half day")
    price = Column(String(100), nullable=False, default="From $30")
    image = Column(String(500), nullable=False, default="/images/art&culture.jpg")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )