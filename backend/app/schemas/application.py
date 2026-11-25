import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class RestaurantApplicationCreate(BaseModel):
    restaurant_name: str = Field(..., min_length=2, max_length=150)
    cuisine_type: str = Field(..., min_length=2, max_length=80)
    description: Optional[str] = Field(None, max_length=1000)
    location: str = Field(..., min_length=2, max_length=255)
    contact_phone: str = Field(..., min_length=5, max_length=30)


class RestaurantApplicationReview(BaseModel):
    decision: str = Field(..., description="APPROVED or REJECTED")
    admin_notes: Optional[str] = Field(None, max_length=500)


class RestaurantApplicationResponse(BaseModel):
    application_id: uuid.UUID
    applicant_user_id: uuid.UUID
    applicant_name: str
    applicant_email: str
    restaurant_name: str
    cuisine_type: str
    description: Optional[str] = None
    location: str
    contact_phone: str
    status: str  # PENDING, APPROVED, REJECTED
    admin_notes: Optional[str] = None
    reviewed_by: Optional[uuid.UUID] = None
    reviewed_at: Optional[datetime] = None
    created_restaurant_id: Optional[uuid.UUID] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
