import uuid
from decimal import Decimal
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.restaurant import Restaurant
from app.models.menu import MenuItem
from app.models.order import FoodOrder
from app.schemas.recommendation import (
    RecommendationRequest,
    RestaurantRecommendation,
    RecommendationResponse,
)
from app.schemas.restaurant import RestaurantResponse
from app.schemas.menu import MenuItemResponse


class RecommendationService:
    """Explainable Multi-Criteria Academic Scoring Engine (MCA-SE).
    Evaluates campus dining options based on transparent criteria weights:
    - Dietary Alignment (30 pts)
    - Budget Fit (25 pts)
    - Preparation Speed (20 pts)
    - Quality Rating (15 pts)
    - Prior Affinity / Order History (10 pts)
    """

    @classmethod
    def get_recommendations(
        cls,
        db: Session,
        user_id: Optional[uuid.UUID],
        req: RecommendationRequest,
        limit: int = 10,
    ) -> RecommendationResponse:
        active_restaurants = (
            db.query(Restaurant)
            .filter(Restaurant.is_approved == True, Restaurant.is_active == True)
            .all()
        )

        # Retrieve user prior restaurant order frequency if authenticated
        past_order_restaurants = set()
        if user_id:
            prior = (
                db.query(FoodOrder.restaurant_id)
                .filter(FoodOrder.user_id == user_id)
                .distinct()
                .all()
            )
            past_order_restaurants = {p[0] for p in prior}

        scored_recommendations: List[RestaurantRecommendation] = []

        for r in active_restaurants:
            score = 0.0
            reasons = []

            # Filter items belonging to this restaurant
            items_query = db.query(MenuItem).filter(
                MenuItem.restaurant_id == r.restaurant_id,
                MenuItem.is_available == True,
            )

            # 1. Cuisine Alignment
            if req.cuisine_preference and req.cuisine_preference.upper() != "ALL":
                if req.cuisine_preference.lower() in r.cuisine_type.lower():
                    score += 15.0
                    reasons.append(f"Specializes in your preferred cuisine: {r.cuisine_type}")
                else:
                    score -= 5.0

            # 2. Dietary Alignment (30 pts)
            target_dietary = req.dietary_preference.upper() if req.dietary_preference else "ANY"
            if target_dietary != "ANY":
                dietary_items = items_query.filter(MenuItem.dietary_type == target_dietary).all()
                if dietary_items:
                    score += 30.0
                    opt_plural = "option" if len(dietary_items) == 1 else "options"
                    reasons.append(f"Offers {len(dietary_items)} verified {target_dietary} {opt_plural}")
                    matching_items = dietary_items
                else:
                    # Skip restaurant if strict dietary preference has 0 matching items
                    continue
            else:
                score += 15.0
                matching_items = items_query.all()

            if not matching_items:
                continue

            # 3. Budget Fit (25 pts)
            if req.max_budget:
                affordable_items = [it for it in matching_items if it.price <= req.max_budget]
                if affordable_items:
                    min_price = min(it.price for it in affordable_items)
                    score += 25.0
                    reasons.append(f"Affordable meal options starting at ₹{min_price} (under your ₹{req.max_budget} budget)")
                    matching_items = affordable_items
                else:
                    score -= 10.0
            else:
                score += 15.0
                avg_item_price = sum(it.price for it in matching_items) / len(matching_items)
                if avg_item_price < Decimal("150.00"):
                    reasons.append(f"Student-friendly pricing (average meal ~₹{round(avg_item_price)})")

            # 4. Preparation Speed (20 pts)
            prep_time = r.estimated_prep_time_minutes
            if req.max_prep_time_minutes and prep_time <= req.max_prep_time_minutes:
                score += 20.0
                reasons.append(f"Fast preparation time ({prep_time} mins meets your <= {req.max_prep_time_minutes} min schedule)")
            elif prep_time <= 10:
                score += 20.0
                reasons.append(f"Express turnaround: ready in ~{prep_time} minutes")
            elif prep_time <= 20:
                score += 12.0
            else:
                score += 5.0

            # 5. Quality Rating (15 pts)
            rating_float = float(r.rating)
            if rating_float >= 4.7:
                score += 15.0
                reasons.append(f"Top campus rated ({r.rating}★ across {r.review_count} student reviews)")
            elif rating_float >= 4.0:
                score += 10.0
                reasons.append(f"Well-rated by students ({r.rating}★)")
            else:
                score += 5.0

            # 6. Prior Affinity (10 pts)
            if r.restaurant_id in past_order_restaurants:
                score += 10.0
                reasons.append("Based on your previous orders and positive campus history")

            # Top suggested items (up to 3)
            suggested = [MenuItemResponse.model_validate(it) for it in matching_items[:3]]

            scored_recommendations.append(
                RestaurantRecommendation(
                    restaurant=RestaurantResponse.model_validate(r),
                    overall_score=round(min(score, 100.0), 1),
                    reasons=reasons,
                    suggested_items=suggested,
                )
            )

        # Sort descending by score
        scored_recommendations.sort(key=lambda x: x.overall_score, reverse=True)

        return RecommendationResponse(
            total_recommendations=len(scored_recommendations[:limit]),
            algorithm="Explainable Multi-Criteria Academic Scoring Engine (MCA-SE)",
            recommendations=scored_recommendations[:limit],
        )
