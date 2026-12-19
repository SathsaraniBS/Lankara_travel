import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from database import Base


class AdventureTrip(Base):
    __tablename__ = "adventure_trips"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False, index=True)  # water, hiking, wildlife
    location = Column(String(150), nullable=False, index=True)
    price = Column(Float, nullable=False)
    rating = Column(Float, nullable=False, default=4.8)
    duration = Column(String(100), nullable=False)
    image = Column(String(500), nullable=False, default="/images/adventures_trips.jpg")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )