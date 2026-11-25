import uuid
from datetime import datetime, time
from sqlalchemy import (
    Column,
    String,
    Text,
    Boolean,
    Numeric,
    Integer,
    ForeignKey,
    DateTime,
    Time,
    Index,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.types import TypeDecorator, CHAR
from sqlalchemy.orm import relationship
from app.db.session import Base


class GUID(TypeDecorator):
    """Platform-independent GUID/UUID type stored as CHAR(36).
    Transparently converts between Python uuid.UUID and database CHAR(36).
    """
    impl = CHAR(36)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value).strip())


class Restaurant(Base):
    __tablename__ = "restaurants"

    restaurant_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    name = Column(String(150), nullable=False, index=True)
    slug = Column(String(160), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    cuisine_type = Column(String(80), nullable=False, index=True)  # e.g., South Indian, Italian, Bowls, Beverages
    location = Column(String(255), nullable=False)  # Specific building or campus spot
    category = Column(String(30), default="INSIDE_CAMPUS", nullable=False, index=True)  # INSIDE_CAMPUS, OUTSIDE_CAMPUS
    address = Column(String(255), nullable=True)  # Full address (e.g., Bettenahalli, Chapparkallu Road)
    latitude = Column(Numeric(9, 6), nullable=True)
    longitude = Column(Numeric(9, 6), nullable=True)
    distance_km = Column(Numeric(4, 2), default=0.00, nullable=False)
    price_range = Column(String(20), default="₹₹", nullable=True)
    dietary_categories = Column(String(100), default="VEG, NON_VEG", nullable=True)
    pickup_instructions = Column(Text, nullable=True)
    contact_phone = Column(String(30), nullable=True)
    contact_email = Column(String(120), nullable=True)
    rating = Column(Numeric(3, 2), default=0.00, nullable=False)
    review_count = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    is_approved = Column(Boolean, default=True, nullable=False, index=True)
    logo_url = Column(String(500), nullable=True)
    banner_url = Column(String(500), nullable=True)
    estimated_prep_time_minutes = Column(Integer, default=15, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    operating_hours = relationship("RestaurantOperatingHour", back_populates="restaurant", cascade="all, delete-orphan")
    categories = relationship("MenuCategory", back_populates="restaurant", cascade="all, delete-orphan")
    items = relationship("MenuItem", back_populates="restaurant", cascade="all, delete-orphan")
    orders = relationship("FoodOrder", back_populates="restaurant")
    vendor_memberships = relationship("VendorMembership", back_populates="restaurant", cascade="all, delete-orphan")
    reviews = relationship("RestaurantReview", back_populates="restaurant", cascade="all, delete-orphan")
    stop_associations = relationship("RestaurantBusStopAssociation", back_populates="restaurant", cascade="all, delete-orphan")


class RestaurantOperatingHour(Base):
    __tablename__ = "restaurant_operating_hours"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week = Column(Integer, nullable=False)  # 0=Monday, 6=Sunday
    open_time = Column(Time, nullable=False)
    close_time = Column(Time, nullable=False)
    is_closed = Column(Boolean, default=False, nullable=False)

    restaurant = relationship("Restaurant", back_populates="operating_hours")

    __table_args__ = (
        UniqueConstraint("restaurant_id", "day_of_week", name="uq_restaurant_day"),
    )


class VendorMembership(Base):
    __tablename__ = "vendor_memberships"

    membership_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(GUID, nullable=False, index=True)  # Platform identity user_id
    restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(30), default="OWNER", nullable=False)  # OWNER, MANAGER, STAFF
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    restaurant = relationship("Restaurant", back_populates="vendor_memberships")

    __table_args__ = (
        UniqueConstraint("user_id", "restaurant_id", name="uq_user_restaurant_membership"),
    )


class RestaurantApplication(Base):
    __tablename__ = "restaurant_applications"

    application_id = Column(GUID, primary_key=True, default=uuid.uuid4)
    applicant_user_id = Column(GUID, nullable=False, index=True)
    applicant_name = Column(String(120), nullable=False)
    applicant_email = Column(String(120), nullable=False)
    restaurant_name = Column(String(150), nullable=False)
    cuisine_type = Column(String(80), nullable=False)
    description = Column(Text, nullable=True)
    location = Column(String(255), nullable=False)
    contact_phone = Column(String(30), nullable=False)
    status = Column(String(30), default="PENDING", nullable=False, index=True)  # PENDING, APPROVED, REJECTED
    admin_notes = Column(Text, nullable=True)
    reviewed_by = Column(GUID, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class RestaurantBusStopAssociation(Base):
    __tablename__ = "restaurant_bus_stop_associations"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    restaurant_id = Column(GUID, ForeignKey("restaurants.restaurant_id", ondelete="CASCADE"), nullable=False, index=True)
    stop_id = Column(GUID, nullable=False, index=True)  # Transportation Stop UUID
    stop_name = Column(String(150), nullable=False)     # Snapshot / label for fast display
    stop_code = Column(String(30), nullable=False)      # e.g., STOP-01
    walking_time_minutes = Column(Integer, default=3, nullable=False)
    distance_meters = Column(Integer, default=200, nullable=False)
    is_primary = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    restaurant = relationship("Restaurant", back_populates="stop_associations")

    __table_args__ = (
        UniqueConstraint("restaurant_id", "stop_id", name="uq_restaurant_stop_association"),
    )
