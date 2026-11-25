import uuid
from decimal import Decimal
from datetime import datetime, timezone, time
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status

from app.models.restaurant import (
    Restaurant,
    RestaurantOperatingHour,
    VendorMembership,
    RestaurantApplication,
)
from app.models.order import FoodOrder
from app.services.vendor_service import slugify


class AdminService:

    @staticmethod
    def list_applications(
        db: Session,
        status_filter: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[RestaurantApplication]:
        query = db.query(RestaurantApplication)
        if status_filter and status_filter.upper() != "ALL":
            query = query.filter(RestaurantApplication.status == status_filter.upper())
        return query.order_by(RestaurantApplication.created_at.desc()).offset(offset).limit(limit).all()

    @staticmethod
    def review_application(
        db: Session,
        application_id: uuid.UUID,
        decision: str,
        admin_user_id: uuid.UUID,
        admin_notes: Optional[str] = None,
    ) -> RestaurantApplication:
        app = db.query(RestaurantApplication).filter(RestaurantApplication.application_id == application_id).first()
        if not app:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

        if app.status != "PENDING":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Application has already been evaluated as '{app.status}'",
            )

        now = datetime.now(timezone.utc)
        normalized_decision = decision.upper().strip()

        if normalized_decision not in ["APPROVED", "REJECTED"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Decision must be either 'APPROVED' or 'REJECTED'",
            )

        app.status = normalized_decision
        app.admin_notes = admin_notes
        app.reviewed_by = admin_user_id
        app.reviewed_at = now

        if normalized_decision == "APPROVED":
            # Generate unique slug
            base_slug = slugify(app.restaurant_name)
            slug = base_slug
            idx = 1
            while db.query(Restaurant).filter(Restaurant.slug == slug).first():
                slug = f"{base_slug}-{idx}"
                idx += 1

            new_restaurant = Restaurant(
                restaurant_id=uuid.uuid4(),
                name=app.restaurant_name,
                slug=slug,
                description=app.description or f"Welcome to {app.restaurant_name}.",
                cuisine_type=app.cuisine_type,
                location=app.location,
                contact_phone=app.contact_phone,
                contact_email=app.applicant_email,
                is_active=True,
                is_approved=True,
                estimated_prep_time_minutes=15,
            )
            db.add(new_restaurant)
            db.flush()

            # Add default operating hours Monday to Sunday
            for day in range(7):
                db.add(RestaurantOperatingHour(
                    id=uuid.uuid4(),
                    restaurant_id=new_restaurant.restaurant_id,
                    day_of_week=day,
                    open_time=time(8, 0),
                    close_time=time(22, 0),
                    is_closed=False,
                ))

            # Bind applicant as verified OWNER
            db.add(VendorMembership(
                membership_id=uuid.uuid4(),
                user_id=app.applicant_user_id,
                restaurant_id=new_restaurant.restaurant_id,
                role="OWNER",
                is_active=True,
            ))

            app.created_restaurant_id = new_restaurant.restaurant_id

        db.commit()
        db.refresh(app)
        return app

    @staticmethod
    def toggle_restaurant_status(
        db: Session,
        restaurant_id: uuid.UUID,
        is_active: bool,
    ) -> Restaurant:
        restaurant = db.query(Restaurant).filter(Restaurant.restaurant_id == restaurant_id).first()
        if not restaurant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")
        restaurant.is_active = is_active
        db.commit()
        db.refresh(restaurant)
        return restaurant

    @staticmethod
    def assign_vendor(
        db: Session,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        role: str = "OWNER",
    ) -> VendorMembership:
        restaurant = db.query(Restaurant).filter(Restaurant.restaurant_id == restaurant_id).first()
        if not restaurant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")

        membership = (
            db.query(VendorMembership)
            .filter(
                VendorMembership.restaurant_id == restaurant_id,
                VendorMembership.user_id == user_id,
            )
            .first()
        )
        if membership:
            membership.role = role
            membership.is_active = True
        else:
            membership = VendorMembership(
                membership_id=uuid.uuid4(),
                user_id=user_id,
                restaurant_id=restaurant_id,
                role=role,
                is_active=True,
            )
            db.add(membership)

        db.commit()
        db.refresh(membership)
        return membership

    @staticmethod
    def get_food_platform_overview(db: Session) -> Dict[str, Any]:
        total_restaurants = db.query(func.count(Restaurant.restaurant_id)).scalar() or 0
        active_restaurants = db.query(func.count(Restaurant.restaurant_id)).filter(Restaurant.is_active == True).scalar() or 0
        pending_apps = (
            db.query(func.count(RestaurantApplication.application_id))
            .filter(RestaurantApplication.status == "PENDING")
            .scalar() or 0
        )
        total_orders = db.query(func.count(FoodOrder.order_id)).scalar() or 0
        completed_orders = (
            db.query(func.count(FoodOrder.order_id))
            .filter(FoodOrder.status == "COMPLETED")
            .scalar() or 0
        )
        total_revenue = (
            db.query(func.sum(FoodOrder.total_amount))
            .filter(FoodOrder.status == "COMPLETED")
            .scalar() or Decimal("0.00")
        )

        return {
            "total_restaurants": total_restaurants,
            "active_restaurants": active_restaurants,
            "pending_applications": pending_apps,
            "total_orders": total_orders,
            "completed_orders": completed_orders,
            "total_revenue": Decimal(str(total_revenue)),
        }
