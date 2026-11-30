import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Text,
    Numeric,
    Integer,
    ForeignKey,
    DateTime,
    Index,
)
from sqlalchemy.orm import relationship
from app.db.session import Base
from app.models.restaurant import GUID


class FoodOrder(Base):
    __tablename__ = "food_orders"

    order_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    order_number = Column(String(30), unique=True, nullable=False, index=True)
    user_id = Column(GUID, nullable=False, index=True)
    restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="RESTRICT"), nullable=False, index=True)
    status = Column(String(30), default="PLACED", nullable=False, index=True)
    # Allowed: PLACED -> ACCEPTED -> PREPARING -> READY -> COMPLETED, or CANCELLED, REJECTED

    subtotal_amount = Column(Numeric(10, 2), nullable=False)
    tax_amount = Column(Numeric(10, 2), default=0.00, nullable=False)
    fee_amount = Column(Numeric(10, 2), default=0.00, nullable=False)  # campus service fee / packaging
    total_amount = Column(Numeric(10, 2), nullable=False)

    payment_method = Column(String(40), default="PAY_ON_PICKUP", nullable=False)
    payment_status = Column(String(30), default="PENDING", nullable=False)  # PENDING, PAID_ON_PICKUP, CANCELLED

    pickup_code = Column(String(10), nullable=False, index=True)  # 6-digit student pickup code
    pickup_verification_hash = Column(String(128), nullable=False)
    pickup_verified_at = Column(DateTime, nullable=True)
    failed_pickup_attempts = Column(Integer, default=0, nullable=False)

    idempotency_key = Column(String(100), unique=True, nullable=True, index=True)
    special_instructions = Column(Text, nullable=True)
    estimated_prep_minutes = Column(Integer, default=15, nullable=False)
    estimated_pickup_time = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    restaurant = relationship("Restaurant", back_populates="orders")
    items = relationship("FoodOrderItem", back_populates="order", cascade="all, delete-orphan")
    status_history = relationship("OrderStatusHistory", back_populates="order", cascade="all, delete-orphan")
    review = relationship("RestaurantReview", back_populates="order", uselist=False)


class FoodOrderItem(Base):
    __tablename__ = "food_order_items"

    order_item_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    order_id = Column(GUID, ForeignKey("food_orders.order_id", ondelete="CASCADE"), nullable=False, index=True)
    item_id = Column(GUID, ForeignKey("menu_items.item_id", ondelete="SET NULL"), nullable=True)
    item_name_snapshot = Column(String(120), nullable=False)
    unit_price_snapshot = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    total_price_snapshot = Column(Numeric(10, 2), nullable=False)
    special_instructions = Column(String(255), nullable=True)

    order = relationship("FoodOrder", back_populates="items")
    item = relationship("MenuItem")


class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"

    history_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    order_id = Column(GUID, ForeignKey("food_orders.order_id", ondelete="CASCADE"), nullable=False, index=True)
    from_status = Column(String(30), nullable=False)
    to_status = Column(String(30), nullable=False)
    changed_by_user_id = Column(GUID, nullable=True)
    note = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    order = relationship("FoodOrder", back_populates="status_history")
