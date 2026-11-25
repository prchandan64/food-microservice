import uuid
import re
from decimal import Decimal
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
from app.models.menu import MenuCategory, MenuItem
from app.models.order import FoodOrder, FoodOrderItem
from app.schemas.menu import (
    MenuCategoryCreate,
    MenuCategoryUpdate,
    MenuItemCreate,
    MenuItemUpdate,
)
from app.schemas.restaurant import RestaurantUpdate


def slugify(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r'[^\w\s-]', '', s)
    s = re.sub(r'[\s_-]+', '-', s)
    return s[:150]


class VendorService:

    @staticmethod
    def verify_vendor_access(db: Session, user_id: uuid.UUID, restaurant_id: uuid.UUID, role: str) -> VendorMembership:
        """Enforces that acting user is authorized vendor or admin for the specific restaurant."""
        if role == "ADMIN":
            # Admin has operational bypass
            return None
        membership = (
            db.query(VendorMembership)
            .filter(
                VendorMembership.user_id == user_id,
                VendorMembership.restaurant_id == restaurant_id,
                VendorMembership.is_active == True,
            )
            .first()
        )
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: You do not manage this restaurant",
            )
        return membership

    @staticmethod
    def get_vendor_restaurants(db: Session, user_id: uuid.UUID, role: str) -> List[Restaurant]:
        """Returns all restaurants this user owns or manages. If admin, returns all."""
        if role == "ADMIN":
            return db.query(Restaurant).order_by(Restaurant.name.asc()).all()
        return (
            db.query(Restaurant)
            .join(VendorMembership, VendorMembership.restaurant_id == Restaurant.restaurant_id)
            .filter(
                VendorMembership.user_id == user_id,
                VendorMembership.is_active == True,
            )
            .order_by(Restaurant.name.asc())
            .all()
        )

    @staticmethod
    def submit_application(
        db: Session,
        applicant_user_id: uuid.UUID,
        applicant_name: str,
        applicant_email: str,
        restaurant_name: str,
        cuisine_type: str,
        description: Optional[str],
        location: str,
        contact_phone: str,
    ) -> RestaurantApplication:
        app = RestaurantApplication(
            application_id=uuid.uuid4(),
            applicant_user_id=applicant_user_id,
            applicant_name=applicant_name,
            applicant_email=applicant_email,
            restaurant_name=restaurant_name,
            cuisine_type=cuisine_type,
            description=description,
            location=location,
            contact_phone=contact_phone,
            status="PENDING",
        )
        db.add(app)
        db.commit()
        db.refresh(app)
        return app

    @staticmethod
    def list_user_applications(db: Session, user_id: uuid.UUID) -> List[RestaurantApplication]:
        return (
            db.query(RestaurantApplication)
            .filter(RestaurantApplication.applicant_user_id == user_id)
            .order_by(RestaurantApplication.created_at.desc())
            .all()
        )

    @classmethod
    def update_restaurant_profile(
        cls,
        db: Session,
        restaurant_id: uuid.UUID,
        data: RestaurantUpdate,
        user_id: uuid.UUID,
        role: str,
    ) -> Restaurant:
        cls.verify_vendor_access(db, user_id, restaurant_id, role)
        restaurant = db.query(Restaurant).filter(Restaurant.restaurant_id == restaurant_id).first()
        if not restaurant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Restaurant not found")

        for key, val in data.model_dump(exclude_unset=True).items():
            setattr(restaurant, key, val)

        db.commit()
        db.refresh(restaurant)
        return restaurant

    # Category CRUD
    @classmethod
    def create_category(
        cls,
        db: Session,
        restaurant_id: uuid.UUID,
        data: MenuCategoryCreate,
        user_id: uuid.UUID,
        role: str,
    ) -> MenuCategory:
        cls.verify_vendor_access(db, user_id, restaurant_id, role)
        category = MenuCategory(
            category_id=uuid.uuid4(),
            restaurant_id=restaurant_id,
            name=data.name,
            description=data.description,
            display_order=data.display_order,
            is_active=data.is_active,
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @classmethod
    def update_category(
        cls,
        db: Session,
        category_id: uuid.UUID,
        data: MenuCategoryUpdate,
        user_id: uuid.UUID,
        role: str,
    ) -> MenuCategory:
        category = db.query(MenuCategory).filter(MenuCategory.category_id == category_id).first()
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        cls.verify_vendor_access(db, user_id, category.restaurant_id, role)

        for key, val in data.model_dump(exclude_unset=True).items():
            setattr(category, key, val)

        db.commit()
        db.refresh(category)
        return category

    @classmethod
    def delete_category(cls, db: Session, category_id: uuid.UUID, user_id: uuid.UUID, role: str) -> None:
        category = db.query(MenuCategory).filter(MenuCategory.category_id == category_id).first()
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
        cls.verify_vendor_access(db, user_id, category.restaurant_id, role)
        db.delete(category)
        db.commit()

    # Menu Item CRUD
    @classmethod
    def create_menu_item(
        cls,
        db: Session,
        restaurant_id: uuid.UUID,
        data: MenuItemCreate,
        user_id: uuid.UUID,
        role: str,
    ) -> MenuItem:
        cls.verify_vendor_access(db, user_id, restaurant_id, role)
        # Ensure category belongs to same restaurant
        category = (
            db.query(MenuCategory)
            .filter(
                MenuCategory.category_id == data.category_id,
                MenuCategory.restaurant_id == restaurant_id,
            )
            .first()
        )
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category does not belong to this restaurant",
            )

        item = MenuItem(
            item_id=uuid.uuid4(),
            restaurant_id=restaurant_id,
            category_id=data.category_id,
            name=data.name,
            description=data.description,
            price=data.price,
            dietary_type=data.dietary_type.upper(),
            is_available=data.is_available,
            inventory_count=data.inventory_count,
            preparation_time_minutes=data.preparation_time_minutes,
            image_url=data.image_url,
            calories=data.calories,
            spice_level=data.spice_level.upper(),
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @classmethod
    def update_menu_item(
        cls,
        db: Session,
        item_id: uuid.UUID,
        data: MenuItemUpdate,
        user_id: uuid.UUID,
        role: str,
    ) -> MenuItem:
        item = db.query(MenuItem).filter(MenuItem.item_id == item_id).first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
        cls.verify_vendor_access(db, user_id, item.restaurant_id, role)

        update_dict = data.model_dump(exclude_unset=True)
        if "category_id" in update_dict and update_dict["category_id"] is not None:
            cat = (
                db.query(MenuCategory)
                .filter(
                    MenuCategory.category_id == update_dict["category_id"],
                    MenuCategory.restaurant_id == item.restaurant_id,
                )
                .first()
            )
            if not cat:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Category does not belong to this restaurant",
                )

        if "dietary_type" in update_dict and update_dict["dietary_type"]:
            update_dict["dietary_type"] = update_dict["dietary_type"].upper()
        if "spice_level" in update_dict and update_dict["spice_level"]:
            update_dict["spice_level"] = update_dict["spice_level"].upper()

        for key, val in update_dict.items():
            setattr(item, key, val)

        db.commit()
        db.refresh(item)
        return item

    @classmethod
    def delete_menu_item(cls, db: Session, item_id: uuid.UUID, user_id: uuid.UUID, role: str) -> None:
        item = db.query(MenuItem).filter(MenuItem.item_id == item_id).first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
        cls.verify_vendor_access(db, user_id, item.restaurant_id, role)
        db.delete(item)
        db.commit()

    # Vendor Order Processing
    @classmethod
    def list_restaurant_orders(
        cls,
        db: Session,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        role: str,
        status_filter: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[FoodOrder]:
        cls.verify_vendor_access(db, user_id, restaurant_id, role)
        query = db.query(FoodOrder).filter(FoodOrder.restaurant_id == restaurant_id)
        if status_filter:
            query = query.filter(FoodOrder.status == status_filter.upper())
        return query.order_by(FoodOrder.created_at.desc()).offset(offset).limit(limit).all()

    @classmethod
    def get_restaurant_sales_summary(
        cls,
        db: Session,
        restaurant_id: uuid.UUID,
        user_id: uuid.UUID,
        role: str,
    ) -> Dict[str, Any]:
        cls.verify_vendor_access(db, user_id, restaurant_id, role)
        total_orders = db.query(func.count(FoodOrder.order_id)).filter(FoodOrder.restaurant_id == restaurant_id).scalar() or 0
        completed_orders = (
            db.query(func.count(FoodOrder.order_id))
            .filter(FoodOrder.restaurant_id == restaurant_id, FoodOrder.status == "COMPLETED")
            .scalar() or 0
        )
        active_orders = (
            db.query(func.count(FoodOrder.order_id))
            .filter(
                FoodOrder.restaurant_id == restaurant_id,
                FoodOrder.status.in_(["PLACED", "ACCEPTED", "PREPARING", "READY"]),
            )
            .scalar() or 0
        )
        total_revenue = (
            db.query(func.sum(FoodOrder.total_amount))
            .filter(FoodOrder.restaurant_id == restaurant_id, FoodOrder.status == "COMPLETED")
            .scalar() or Decimal("0.00")
        )

        return {
            "restaurant_id": restaurant_id,
            "total_orders": total_orders,
            "completed_orders": completed_orders,
            "active_orders": active_orders,
            "total_revenue": Decimal(str(total_revenue)),
            "average_order_value": (
                Decimal(str(round(total_revenue / completed_orders, 2)))
                if completed_orders > 0
                else Decimal("0.00")
            ),
        }
