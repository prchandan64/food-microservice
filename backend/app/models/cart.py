import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Integer,
    ForeignKey,
    DateTime,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.db.session import Base
from app.models.restaurant import GUID


class Cart(Base):
    __tablename__ = "carts"

    cart_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID, nullable=False, unique=True, index=True)  # One active cart per user
    restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    restaurant = relationship("Restaurant")
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")


class CartItem(Base):
    __tablename__ = "cart_items"

    cart_item_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    cart_id = Column(GUID, ForeignKey("carts.cart_id", ondelete="CASCADE"), nullable=False, index=True)
    item_id = Column(GUID, ForeignKey("menu_items.item_id", ondelete="CASCADE"), nullable=False, index=True)
    quantity = Column(Integer, default=1, nullable=False)
    special_instructions = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    cart = relationship("Cart", back_populates="items")
    item = relationship("MenuItem")

    __table_args__ = (
        UniqueConstraint("cart_id", "item_id", name="uq_cart_item"),
    )
