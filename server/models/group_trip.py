import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from database import Base


class GroupTrip(Base):
    __tablename__ = "group_trips"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(200), nullable=False)
    tag = Column(String(100), nullable=False, default="Featured")
    location = Column(String(150), nullable=False, index=True)
    duration = Column(String(100), nullable=False)
    trip_type = Column(String(50), nullable=True, index=True)  # adventure, beach, wildlife, culture
    travel_period = Column(String(50), nullable=True, index=True)  # oct, nov, dec, etc.
    group_size = Column(String(50), nullable=True)  # small, medium, large
    tags = Column(JSON, nullable=False, default=list)
    price = Column(Float, nullable=False)
    image = Column(String(500), nullable=False, default="/images/ella.jpg")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class GroupTripTestimonial(Base):
    __tablename__ = "group_trip_testimonials"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    quote = Column(Text, nullable=False)
    name = Column(String(120), nullable=False)
    country = Column(String(100), nullable=False)
    rating = Column(Integer, nullable=False, default=5)
    avatar = Column(String(500), nullable=False, default="/images/colombo.jpg")
    is_featured = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )