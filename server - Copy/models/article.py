import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base


class Article(Base):
    __tablename__ = "articles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    slug = Column(String(200), unique=True, index=True, nullable=False)
    category = Column(String(100), nullable=False, default="Travel Guides")
    title = Column(String(250), nullable=False)
    subtitle = Column(Text, nullable=True)
    intro = Column(Text, nullable=True)
    hero_image = Column(String(500), nullable=False, default="/images/sigiriya.jpg")
    featured_image = Column(String(500), nullable=True)
    featured_location = Column(String(150), nullable=True)

    author_name = Column(String(150), nullable=False, default="Sanduni Sathsarani")
    author_role = Column(String(150), nullable=False, default="Travel Writer")
    author_bio = Column(Text, nullable=True)
    author_avatar = Column(String(500), nullable=True)

    published_label = Column(String(50), nullable=True)
    read_time = Column(String(50), nullable=False, default="5 min read")
    views_count = Column(Integer, nullable=False, default=0)
    is_featured = Column(Boolean, default=True, nullable=False)
    is_published = Column(Boolean, default=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    days = relationship(
        "ArticleDay",
        back_populates="article",
        cascade="all, delete-orphan",
        order_by="ArticleDay.day_number",
    )


class ArticleDay(Base):
    __tablename__ = "article_days"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    article_id = Column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    day_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    duration_label = Column(String(100), nullable=True)
    category_label = Column(String(100), nullable=True)
    description = Column(Text, nullable=False)
    highlights = Column(JSON, nullable=False, default=list)
    gallery = Column(JSON, nullable=False, default=list)

    article = relationship("Article", back_populates="days")


class NewsletterSubscriber(Base):
    __tablename__ = "newsletter_subscribers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    subscribed_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )