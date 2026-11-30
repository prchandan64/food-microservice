import uuid
from decimal import Decimal
from typing import Optional, List, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func
from fastapi import HTTPException, status

from app.models.restaurant import Restaurant, RestaurantOperatingHour, RestaurantBusStopAssociation
from app.models.menu import MenuCategory, MenuItem
from app.models.review import RestaurantReview
from app.schemas.restaurant import RestaurantResponse, RestaurantDetailResponse


class RestaurantService:

    @staticmethod
    def list_restaurants(
        db: Session,
        search: Optional[str] = None,
        cuisine_type: Optional[str] = None,
        dietary_type: Optional[str] = None,
        category: Optional[str] = None,
        max_prep_time: Optional[int] = None,
        stop_id: Optional[uuid.UUID] = None,
        sort_by: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Restaurant]:
        """Query active and approved restaurants with flexible Vidyashilp campus filtering."""
        query = db.query(Restaurant).filter(
            Restaurant.is_approved == True,
            Restaurant.is_active == True,
        )

        if category and category.upper() not in ["ALL", "ANY"]:
            query = query.filter(Restaurant.category == category.upper())

        if search:
            search_term = f"%{search.strip()}%"
            # Match restaurant name, description, cuisine, or contained menu item names
            matching_item_restaurants = (
                db.query(MenuItem.restaurant_id)
                .filter(MenuItem.name.ilike(search_term))
                .subquery()
            )
            query = query.filter(
                or_(
                    Restaurant.name.ilike(search_term),
                    Restaurant.description.ilike(search_term),
                    Restaurant.cuisine_type.ilike(search_term),
                    Restaurant.location.ilike(search_term),
                    Restaurant.address.ilike(search_term),
                    Restaurant.restaurant_id.in_(matching_item_restaurants),
                )
            )

        if cuisine_type and cuisine_type.upper() != "ALL":
            query = query.filter(Restaurant.cuisine_type.ilike(f"%{cuisine_type.strip()}%"))

        if max_prep_time:
            query = query.filter(Restaurant.estimated_prep_time_minutes <= max_prep_time)

        if stop_id:
            query = query.join(
                RestaurantBusStopAssociation,
                RestaurantBusStopAssociation.restaurant_id == Restaurant.restaurant_id,
            ).filter(RestaurantBusStopAssociation.stop_id == stop_id)

        if dietary_type and dietary_type.upper() != "ANY":
            diet_upper = dietary_type.upper()
            if diet_upper == "VEG":
                # Pure Vegetarian: does not serve non-veg
                query = query.filter(
                    Restaurant.dietary_categories.ilike("%VEG%"),
                    ~Restaurant.dietary_categories.ilike("%NON_VEG%"),
                )
            elif diet_upper == "VEGAN":
                query = query.filter(Restaurant.dietary_categories.ilike("%VEGAN%"))
            elif diet_upper == "NON_VEG":
                query = query.filter(Restaurant.dietary_categories.ilike("%NON_VEG%"))
            else:
                query = query.filter(Restaurant.dietary_categories.ilike(f"%{diet_upper}%"))

        # Dynamic sorting
        if sort_by == "distance":
            query = query.order_by(Restaurant.distance_km.asc(), Restaurant.rating.desc())
        elif sort_by == "rating":
            query = query.order_by(Restaurant.rating.desc(), Restaurant.review_count.desc())
        elif sort_by == "prep_time":
            query = query.order_by(Restaurant.estimated_prep_time_minutes.asc())
        elif sort_by == "name":
            query = query.order_by(Restaurant.name.asc())
        else:
            # Default: inside campus first, then closest distance, then highest rating
            query = query.order_by(
                Restaurant.category.asc(),
                Restaurant.distance_km.asc(),
                Restaurant.rating.desc(),
            )

        return query.offset(offset).limit(limit).all()

    @staticmethod
    def get_restaurant_by_id_or_slug(db: Session, identifier: str) -> Restaurant:
        """Find restaurant by either UUID, slug, legacy alias, or normalized identifier seamlessly."""
        clean_id = str(identifier).strip()

        # 1. Try as string or UUID primary key
        r = db.query(Restaurant).filter(Restaurant.restaurant_id == clean_id).first()
        if r:
            return r

        try:
            val_uuid = uuid.UUID(clean_id)
            r = db.query(Restaurant).filter(Restaurant.restaurant_id == val_uuid).first()
            if r:
                return r
        except (ValueError, AttributeError):
            pass

        # 2. Try as exact slug
        slug = clean_id.lower()
        r = db.query(Restaurant).filter(Restaurant.slug == slug).first()
        if r:
            return r

        # 3. Known alias mappings for backward compatibility between seed versions
        SLUG_ALIASES = {
            "vidyashilp-central-canteen": "campus-spice-kitchen",
            "shilp-cafe-bakery": "the-green-bistro",
            "the-green-bowl": "milano-pizza-pasta",
            "dragon-wok-express": "brew-and-bite-cafe",
            "campus-spice-kitchen": "vidyashilp-central-canteen",
            "the-green-bistro": "shilp-cafe-bakery",
            "milano-pizza-pasta": "the-green-bowl",
            "brew-and-bite-cafe": "dragon-wok-express",
        }
        if slug in SLUG_ALIASES:
            alias_slug = SLUG_ALIASES[slug]
            r = db.query(Restaurant).filter(Restaurant.slug == alias_slug).first()
            if r:
                return r

        # 4. Fallback partial matching
        r = db.query(Restaurant).filter(Restaurant.name.ilike(f"%{clean_id}%")).first()
        if r:
            return r

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Restaurant '{clean_id}' not found in Vidyashilp Campus directory",
        )

    @staticmethod
    def get_restaurant_by_id(db: Session, restaurant_id: Any) -> Restaurant:
        return RestaurantService.get_restaurant_by_id_or_slug(db, str(restaurant_id))

    @staticmethod
    def get_restaurant_by_slug(db: Session, slug: str) -> Restaurant:
        return RestaurantService.get_restaurant_by_id_or_slug(db, str(slug))

    @staticmethod
    def get_restaurant_menu(db: Session, restaurant_id: Any) -> List[MenuCategory]:
        """Fetch full active menu for a restaurant organized by category."""
        restaurant = RestaurantService.get_restaurant_by_id_or_slug(db, str(restaurant_id))
        categories = (
            db.query(MenuCategory)
            .filter(
                MenuCategory.restaurant_id == restaurant.restaurant_id,
                MenuCategory.is_active == True,
            )
            .order_by(MenuCategory.display_order.asc(), MenuCategory.name.asc())
            .all()
        )
        return categories

    @staticmethod
    def recalculate_restaurant_rating(db: Session, restaurant_id: uuid.UUID) -> None:
        """Atomically updates average rating and review count from confirmed reviews."""
        stats = (
            db.query(
                func.avg(RestaurantReview.rating).label("avg_rating"),
                func.count(RestaurantReview.review_id).label("total_reviews"),
            )
            .filter(RestaurantReview.restaurant_id == restaurant_id)
            .first()
        )

        restaurant = db.query(Restaurant).filter(Restaurant.restaurant_id == restaurant_id).first()
        if restaurant:
            avg_rating = stats.avg_rating if stats and stats.avg_rating is not None else 0.00
            restaurant.rating = Decimal(str(round(avg_rating, 2)))
            restaurant.review_count = stats.total_reviews if stats else 0
            db.commit()
