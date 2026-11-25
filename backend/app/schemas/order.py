import uuid
from decimal import Decimal
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class CheckoutRequest(BaseModel):
    special_instructions: Optional[str] = Field(None, max_length=500)
    idempotency_key: Optional[str] = Field(None, max_length=100)
    payment_method: str = Field("PAY_ON_PICKUP", description="Baseline secure pay on pickup")


class OrderItemResponse(BaseModel):
    order_item_id: uuid.UUID
    item_id: Optional[uuid.UUID]
    item_name_snapshot: str
    unit_price_snapshot: Decimal
    quantity: int
    total_price_snapshot: Decimal
    special_instructions: Optional[str] = None

    class Config:
        from_attributes = True


class OrderStatusHistoryResponse(BaseModel):
    history_id: uuid.UUID
    from_status: str
    to_status: str
    changed_by_user_id: Optional[uuid.UUID] = None
    note: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    order_id: uuid.UUID
    order_number: str
    user_id: uuid.UUID
    restaurant_id: uuid.UUID
    restaurant_name: Optional[str] = None
    status: str  # PLACED, ACCEPTED, PREPARING, READY, COMPLETED, CANCELLED, REJECTED
    subtotal_amount: Decimal
    tax_amount: Decimal
    fee_amount: Decimal
    total_amount: Decimal
    payment_method: str
    payment_status: str
    pickup_code: str  # Revealed to authenticated student owner & assigned vendor
    special_instructions: Optional[str] = None
    estimated_prep_minutes: int
    estimated_pickup_time: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True


class OrderDetailResponse(OrderResponse):
    status_history: List[OrderStatusHistoryResponse] = []


class OrderStatusUpdateRequest(BaseModel):
    status: str = Field(..., description="Target status e.g. ACCEPTED, PREPARING, READY, REJECTED, CANCELLED")
    note: Optional[str] = Field(None, max_length=255)


class PickupVerificationRequest(BaseModel):
    pickup_code: str = Field(..., min_length=4, max_length=10, description="Student pickup code presented at counter")


class PickupVerificationResponse(BaseModel):
    success: bool
    message: str
    order_id: uuid.UUID
    order_number: str
    verified_at: datetime
    status: str
