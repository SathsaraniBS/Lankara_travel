import uuid
from sqlalchemy import Column, String, Integer, Boolean
from sqlalchemy.dialects.postgresql import UUID
from database import Base


class FlightDestination(Base):
    __tablename__ = "flight_destinations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    name = Column(String(150), nullable=False)
    country = Column(String(150), nullable=False)
    price_lkr = Column(Integer, nullable=False)
    image_url = Column(String(500), nullable=False, default="/images/colombo.jpg")
    is_popular = Column(Boolean, default=True, nullable=False)