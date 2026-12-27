import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base


class Hotel(Base):
    __tablename__ = "hotels"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    badge = Column(String(100), nullable=False, default="Popular")
    category_tag = Column(String(100), nullable=False, default="Hotel")
    title = Column(String(200), nullable=False, index=True)
    rating = Column(Float, nullable=False, default=4.5)
    reviews_count = Column(Integer, nullable=False, default=0)
    location = Column(String(150), nullable=False, index=True)
    distance_from_colombo = Column(String(100), nullable=False, default="Colombo")
    amenities = Column(JSON, nullable=False, default=list)
    description = Column(Text, nullable=False, default="")
    price_lkr = Column(Integer, nullable=False, index=True)
    rooms_available = Column(Integer, nullable=False, default=10)
    main_image = Column(String(500), nullable=False, default="/images/unawatuna.jpg")
    gallery = Column(JSON, nullable=False, default=list)
    stars = Column(Integer, nullable=False, default=4)
    hotel_type = Column(String(100), nullable=False, default="Hotel", index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    bookings = relationship("Booking", back_populates="hotel")
