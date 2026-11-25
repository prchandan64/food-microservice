import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    Numeric,
    Integer,
    ForeignKey,
    DateTime,
)
from sqlalchemy.orm import relationship
from app.db.session import Base
from app.models.restaurant import GUID


class MenuCategory(Base):
    __tablename__ = "menu_categories"

    category_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(80), nullable=False)
    description = Column(Text, nullable=True)
    display_order = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    restaurant = relationship("Restaurant", back_populates="categories")
    items = relationship("MenuItem", back_populates="category", cascade="all, delete-orphan")


class MenuItem(Base):
    __tablename__ = "menu_items"

    item_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(GUID, ForeignKey("menu_categories.category_id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)  # Stored as decimal in INR or currency
    dietary_type = Column(String(30), default="VEG", nullable=False)  # VEG, NON_VEG, VEGAN
    is_available = Column(Boolean, default=True, nullable=False, index=True)
    inventory_count = Column(Integer, nullable=True)  # NULL means untracked / unlimited; >=0 means tracked stock
    preparation_time_minutes = Column(Integer, default=10, nullable=False)
    image_url = Column(String(500), nullable=True)
    calories = Column(Integer, nullable=True)
    spice_level = Column(String(20), default="MEDIUM", nullable=False)  # MILD, MEDIUM, SPICY
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    restaurant = relationship("Restaurant", back_populates="items")
    category = relationship("MenuCategory", back_populates="items")
