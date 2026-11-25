import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    ForeignKey,
    DateTime,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.db.session import Base
from app.models.restaurant import GUID


class RestaurantReview(Base):
    __tablename__ = "restaurant_reviews"

    review_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"), nullable=False, index=True)
    order_id = Column(GUID, ForeignKey("food_orders.order_id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    user_id = Column(GUID, nullable=False, index=True)
    rating = Column(Integer, nullable=False)  # 1 to 5 stars
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    restaurant = relationship("Restaurant", back_populates="reviews")
    order = relationship("FoodOrder", back_populates="review")
