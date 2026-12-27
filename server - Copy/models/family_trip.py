import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from database import Base


class FamilyTripDestination(Base):
    __tablename__ = "family_trip_destinations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    badge = Column(String(100), nullable=False, default="Family Friendly")
    title = Column(String(200), nullable=False)
    location = Column(String(150), nullable=False, index=True)
    travel_period = Column(String(50), nullable=True, index=True)  # oct, nov, dec
    family_size = Column(String(50), nullable=True)  # small, medium, large
    trip_type = Column(String(50), nullable=True, index=True)  # beach, wildlife, culture, adventure
    tags = Column(JSON, nullable=False, default=list)
    price = Column(Float, nullable=False)
    image = Column(String(500), nullable=False, default="/images/family-trip3.jpg")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class FamilyTripTestimonial(Base):
    __tablename__ = "family_trip_testimonials"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    quote = Column(Text, nullable=False)
    family = Column(String(150), nullable=False)
    location = Column(String(150), nullable=False)
    rating = Column(Integer, nullable=False, default=5)
    avatar = Column(String(500), nullable=False, default="/images/family-trip3.jpg")
    is_featured = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )