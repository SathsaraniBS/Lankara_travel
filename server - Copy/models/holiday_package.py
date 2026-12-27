import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from database import Base


class HolidayPackage(Base):
    __tablename__ = "holiday_packages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    slug = Column(String(180), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False, index=True)
    destination = Column(String(200), nullable=False)
    duration_days = Column(Integer, nullable=False, default=5)
    badge = Column(String(100), nullable=True)
    category = Column(String(100), nullable=False, index=True)
    image_url = Column(String(500), nullable=False, default="/images/unawatuna.jpg")
    description = Column(Text, nullable=False, default="")
    price_per_person = Column(Float, nullable=False)
    includes_hotel = Column(Boolean, default=True, nullable=False)
    includes_transfers = Column(Boolean, default=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )