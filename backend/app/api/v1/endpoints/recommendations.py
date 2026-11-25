import uuid
from typing import Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user, AuthenticatedUser
from app.services.recommendation_service import RecommendationService
from app.schemas.recommendation import (
    RecommendationRequest,
    RecommendationResponse,
)

router = APIRouter()


@router.post("/", response_model=RecommendationResponse, summary="Get personalized explainable food recommendations")
def get_recommendations_post(
    req: RecommendationRequest,
    limit: int = Query(10, ge=1, le=50),
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return RecommendationService.get_recommendations(
        db=db,
        user_id=current_user.user_id,
        req=req,
        limit=limit,
    )


@router.get("/", response_model=RecommendationResponse, summary="Get explainable food recommendations via query params")
def get_recommendations_get(
    dietary: Optional[str] = Query("ANY", description="VEG, NON_VEG, VEGAN, ANY"),
    cuisine: Optional[str] = Query(None, description="Preferred cuisine"),
    max_budget: Optional[Decimal] = Query(None, gt=0, description="Max meal budget (INR)"),
    max_prep_time: Optional[int] = Query(None, ge=1, le=120, description="Max prep time in minutes"),
    limit: int = Query(10, ge=1, le=50),
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    req = RecommendationRequest(
        dietary_preference=dietary,
        cuisine_preference=cuisine,
        max_budget=max_budget,
        max_prep_time_minutes=max_prep_time,
    )
    return RecommendationService.get_recommendations(
        db=db,
        user_id=current_user.user_id,
        req=req,
        limit=limit,
    )
