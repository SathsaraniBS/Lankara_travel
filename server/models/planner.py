import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base


class PlannerDistrict(Base):
    __tablename__ = "planner_districts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    slug = Column(String(120), unique=True, index=True, nullable=False)
    name = Column(String(150), nullable=False)
    province = Column(String(150), nullable=False)
    image_url = Column(String(500), nullable=False, default="/images/sigiriya.jpg")
    is_popular = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class TripPlan(Base):
    __tablename__ = "trip_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(200), nullable=False, default="Sri Lanka Adventure")
    route_text = Column(String(250), nullable=False, default="Colombo → Kandy → Ella → Galle")
    date_range = Column(String(120), nullable=False, default="10 Apr 2026 - 16 Apr 2026")
    duration_text = Column(String(60), nullable=False, default="7 Days")
    travelers_text = Column(String(80), nullable=False, default="2 Adults")
    trip_type = Column(String(100), nullable=True)
    tags = Column(JSON, nullable=False, default=list)
    estimated_cost_range = Column(String(120), nullable=False, default="LKR 180,000 - 220,000")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    days = relationship(
        "TripPlanDay",
        back_populates="trip_plan",
        cascade="all, delete-orphan",
        order_by="TripPlanDay.day",
    )


class TripPlanDay(Base):
    __tablename__ = "trip_plan_days"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    trip_plan_id = Column(
        UUID(as_uuid=True),
        ForeignKey("trip_plans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    day = Column(Integer, nullable=False)
    date = Column(String(60), nullable=False, default="")
    city = Column(String(150), nullable=False)
    image_url = Column(String(500), nullable=False, default="/images/colombo.jpg")
    spots = Column(JSON, nullable=False, default=list)

    trip_plan = relationship("TripPlan", back_populates="days")