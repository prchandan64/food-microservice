import uuid
from decimal import Decimal
from datetime import datetime, time
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class OperatingHourSchema(BaseModel):
    day_of_week: int = Field(..., ge=0, le=6, description="0=Monday, 6=Sunday")
    open_time: time
    close_time: time
    is_closed: bool = False

    class Config:
        from_attributes = True


class StopAssociationSchema(BaseModel):
    id: uuid.UUID
    stop_id: uuid.UUID
    stop_name: str
    stop_code: str
    walking_time_minutes: int
    distance_meters: int
    is_primary: bool

    class Config:
        from_attributes = True


class RestaurantBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    description: Optional[str] = None
    cuisine_type: str = Field(..., min_length=2, max_length=80)
    location: str = Field(..., min_length=2, max_length=255)
    category: str = Field("INSIDE_CAMPUS", description="INSIDE_CAMPUS or OUTSIDE_CAMPUS")
    address: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    distance_km: Decimal = Decimal("0.00")
    price_range: Optional[str] = "₹₹"
    dietary_categories: Optional[str] = "VEG, NON_VEG"
    pickup_instructions: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    estimated_prep_time_minutes: int = Field(15, ge=1, le=120)
    logo_url: Optional[str] = None
    banner_url: Optional[str] = None


class RestaurantCreate(RestaurantBase):
    slug: Optional[str] = None


class RestaurantUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    cuisine_type: Optional[str] = None
    location: Optional[str] = None
    category: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    distance_km: Optional[Decimal] = None
    price_range: Optional[str] = None
    dietary_categories: Optional[str] = None
    pickup_instructions: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    estimated_prep_time_minutes: Optional[int] = None
    logo_url: Optional[str] = None
    banner_url: Optional[str] = None
    is_active: Optional[bool] = None


class RestaurantResponse(RestaurantBase):
    restaurant_id: uuid.UUID
    slug: str
    rating: Decimal
    review_count: int
    is_active: bool
    is_approved: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RestaurantDetailResponse(RestaurantResponse):
    operating_hours: List[OperatingHourSchema] = []
    stop_associations: List[StopAssociationSchema] = []
