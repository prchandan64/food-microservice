import uuid
from decimal import Decimal
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.schemas.menu import MenuItemResponse


class CartItemAddRequest(BaseModel):
    item_id: uuid.UUID
    quantity: int = Field(1, ge=1, le=50)
    special_instructions: Optional[str] = Field(None, max_length=255)


class CartItemUpdateRequest(BaseModel):
    quantity: int = Field(..., ge=0, le=50)
    special_instructions: Optional[str] = Field(None, max_length=255)


class CartItemResponse(BaseModel):
    cart_item_id: uuid.UUID
    item_id: uuid.UUID
    quantity: int
    special_instructions: Optional[str] = None
    item: Optional[MenuItemResponse] = None
    subtotal: Decimal

    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    cart_id: uuid.UUID
    user_id: uuid.UUID
    restaurant_id: Optional[uuid.UUID] = None
    restaurant_name: Optional[str] = None
    items: List[CartItemResponse] = []
    subtotal_amount: Decimal = Decimal("0.00")
    tax_amount: Decimal = Decimal("0.00")
    fee_amount: Decimal = Decimal("0.00")
    total_amount: Decimal = Decimal("0.00")
    total_items_count: int = 0
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
