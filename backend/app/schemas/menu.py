import uuid
from decimal import Decimal
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class MenuCategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    description: Optional[str] = None
    display_order: int = Field(0, ge=0)
    is_active: bool = True


class MenuCategoryCreate(MenuCategoryBase):
    pass


class MenuCategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    display_order: Optional[int] = None
    is_active: Optional[bool] = None


class MenuItemBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0, decimal_places=2)
    dietary_type: str = Field("VEG", description="VEG, NON_VEG, VEGAN")
    is_available: bool = True
    inventory_count: Optional[int] = Field(None, ge=0)
    preparation_time_minutes: int = Field(10, ge=1, le=120)
    image_url: Optional[str] = None
    calories: Optional[int] = Field(None, ge=0)
    spice_level: str = Field("MEDIUM", description="MILD, MEDIUM, SPICY")


class MenuItemCreate(MenuItemBase):
    category_id: uuid.UUID


class MenuItemUpdate(BaseModel):
    category_id: Optional[uuid.UUID] = None
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    dietary_type: Optional[str] = None
    is_available: Optional[bool] = None
    inventory_count: Optional[int] = None
    preparation_time_minutes: Optional[int] = None
    image_url: Optional[str] = None
    calories: Optional[int] = None
    spice_level: Optional[str] = None


class MenuItemResponse(MenuItemBase):
    item_id: uuid.UUID
    restaurant_id: uuid.UUID
    category_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MenuCategoryResponse(MenuCategoryBase):
    category_id: uuid.UUID
    restaurant_id: uuid.UUID
    items: List[MenuItemResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
