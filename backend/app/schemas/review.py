import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    order_id: Optional[uuid.UUID] = None
    rating: int = Field(..., ge=1, le=5, description="1 to 5 stars")
    comment: Optional[str] = Field(None, max_length=1000)


class ReviewResponse(BaseModel):
    review_id: uuid.UUID
    restaurant_id: uuid.UUID
    order_id: uuid.UUID
    user_id: uuid.UUID
    rating: int
    comment: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
