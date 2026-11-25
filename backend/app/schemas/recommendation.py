import uuid
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field
from app.schemas.restaurant import RestaurantResponse
from app.schemas.menu import MenuItemResponse


class RecommendationRequest(BaseModel):
    dietary_preference: Optional[str] = Field("ANY", description="VEG, NON_VEG, VEGAN, ANY")
    cuisine_preference: Optional[str] = Field(None, description="Optional cuisine filter e.g. Indian, Italian, Bowls")
    max_budget: Optional[Decimal] = Field(None, gt=0, description="Max budget for meal in INR")
    max_prep_time_minutes: Optional[int] = Field(None, ge=1, le=120, description="Max prep time minutes")


class ScoredItem(BaseModel):
    item: MenuItemResponse
    score: float
    reasons: List[str]


class RestaurantRecommendation(BaseModel):
    restaurant: RestaurantResponse
    overall_score: float
    reasons: List[str]
    suggested_items: List[MenuItemResponse] = []


class RecommendationResponse(BaseModel):
    total_recommendations: int
    algorithm: str = "Explainable Multi-Criteria Academic Scoring Engine (MCA-SE)"
    recommendations: List[RestaurantRecommendation] = []
