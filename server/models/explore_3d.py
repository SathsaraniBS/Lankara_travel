import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID
from database import Base


class Explore3DDestination(Base):
    __tablename__ = "explore_3d_destinations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    slug = Column(String(120), unique=True, index=True, nullable=False)
    name = Column(String(200), nullable=False)
    province = Column(String(150), nullable=False)
    temp = Column(String(50), nullable=False, default="28°C")
    season = Column(String(100), nullable=False, default="Year Round")
    elevation = Column(String(100), nullable=False, default="Coastal")
    description = Column(Text, nullable=False, default="")
    highlights = Column(JSON, nullable=False, default=list)
    pos_x = Column(Float, nullable=False, default=0.0)
    pos_y = Column(Float, nullable=False, default=0.0)
    pos_z = Column(Float, nullable=False, default=0.0)
    color_hex = Column(Integer, nullable=False, default=0x10B981)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class Explore3DRouteStop(Base):
    __tablename__ = "explore_3d_route_stops"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    route_slug = Column(String(120), index=True, nullable=False, default="kandy-sigiriya")
    stop_order = Column(Integer, nullable=False, default=1)
    slug = Column(String(120), nullable=False)
    name = Column(String(200), nullable=False)
    subtitle = Column(String(200), nullable=False, default="")
    time_to_next = Column(String(120), nullable=False, default="")
    description = Column(Text, nullable=False, default="")
    image = Column(String(500), nullable=False, default="/images/Kandy.jpg")
    pos_x = Column(Float, nullable=False, default=0.0)
    pos_y = Column(Float, nullable=False, default=0.0)
    pos_z = Column(Float, nullable=False, default=0.0)
    color_hex = Column(Integer, nullable=False, default=0x10B981)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )