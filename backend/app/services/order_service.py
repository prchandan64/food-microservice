import uuid
import secrets
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timedelta, timezone
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status

from app.models.cart import Cart, CartItem
from app.models.menu import MenuItem
from app.models.restaurant import Restaurant, VendorMembership
from app.models.order import FoodOrder, FoodOrderItem, OrderStatusHistory
from app.models.review import RestaurantReview
from app.core.security import generate_pickup_code, hash_pickup_code, verify_pickup_code
from app.services.cart_service import CAMPUS_TAX_RATE, CAMPUS_PACKAGING_FEE
from app.services.restaurant_service import RestaurantService

ALLOWED_TRANSITIONS = {
    "PLACED": ["ACCEPTED", "REJECTED", "CANCELLED"],
    "ACCEPTED": ["PREPARING", "REJECTED"],
    "PREPARING": ["READY"],
    "READY": ["COMPLETED"],
    "COMPLETED": [],
    "CANCELLED": [],
    "REJECTED": [],
}


class OrderService:

    @staticmethod
    def generate_order_number(db: Session) -> str:
        """Generate human-readable sequential order reference number (e.g., FD-2026-1001)."""
        count = db.query(func.count(FoodOrder.order_id)).scalar() or 0
        return f"FD-2026-{1000 + count + 1}"

    @classmethod
    def checkout_cart(
        cls,
        db: Session,
        user_id: uuid.UUID,
        special_instructions: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        payment_method: str = "PAY_ON_PICKUP",
    ) -> FoodOrder:
        """Atomically converts active cart into a confirmed food order.
        1. Checks idempotency key to prevent double submissions.
        2. Validates restaurant is active and approved.
        3. Recalculates all pricing server-side from authoritative MenuItem records.
        4. Validates availability and inventory stock.
        5. Atomically snapshots prices, creates order items, decrements stock, clears cart.
        """
        # 1. Idempotency check
        if idempotency_key:
            existing_order = (
                db.query(FoodOrder)
                .filter(
                    FoodOrder.user_id == user_id,
                    FoodOrder.idempotency_key == idempotency_key,
                )
                .first()
            )
            if existing_order:
                return existing_order

        # 2. Get active cart
        cart = db.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart or not cart.items:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Your cart is empty. Add menu items before checkout.",
            )

        if not cart.restaurant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cart has no associated restaurant",
            )

        restaurant = db.query(Restaurant).filter(Restaurant.restaurant_id == cart.restaurant_id).first()
        if not restaurant or not restaurant.is_active or not restaurant.is_approved:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The selected restaurant is currently closed or inactive",
            )

        # 3. Server-side recalculation & stock verification
        subtotal = Decimal("0.00")
        order_items_to_create = []
        max_item_prep_time = restaurant.estimated_prep_time_minutes

        try:
            for ci in cart.items:
                item = db.query(MenuItem).filter(MenuItem.item_id == ci.item_id).with_for_update().first()
                if not item:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Item with ID {ci.item_id} no longer exists",
                    )
                if not item.is_available:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Item '{item.name}' is currently marked unavailable",
                    )

                # Check and decrement inventory
                if item.inventory_count is not None:
                    if item.inventory_count < ci.quantity:
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Insufficient inventory for '{item.name}'. Available: {item.inventory_count}",
                        )
                    item.inventory_count -= ci.quantity

                unit_price = item.price
                item_total = (unit_price * ci.quantity).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                subtotal += item_total
                if item.preparation_time_minutes > max_item_prep_time:
                    max_item_prep_time = item.preparation_time_minutes

                order_items_to_create.append({
                    "item_id": item.item_id,
                    "item_name_snapshot": item.name,
                    "unit_price_snapshot": unit_price,
                    "quantity": ci.quantity,
                    "total_price_snapshot": item_total,
                    "special_instructions": ci.special_instructions,
                })

            tax_amount = (subtotal * CAMPUS_TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            fee_amount = CAMPUS_PACKAGING_FEE.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            total_amount = (subtotal + tax_amount + fee_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            # Generate pickup verification code
            order_id = uuid.uuid4()
            order_number = cls.generate_order_number(db)
            pickup_code = generate_pickup_code()
            pickup_hash = hash_pickup_code(pickup_code, str(order_id))

            now = datetime.now(timezone.utc)
            estimated_pickup_time = now + timedelta(minutes=max_item_prep_time)

            order = FoodOrder(
                order_id=order_id,
                order_number=order_number,
                user_id=user_id,
                restaurant_id=restaurant.restaurant_id,
                status="PLACED",
                subtotal_amount=subtotal,
                tax_amount=tax_amount,
                fee_amount=fee_amount,
                total_amount=total_amount,
                payment_method=payment_method,
                payment_status="PENDING",
                pickup_code=pickup_code,
                pickup_verification_hash=pickup_hash,
                idempotency_key=idempotency_key,
                special_instructions=special_instructions,
                estimated_prep_minutes=max_item_prep_time,
                estimated_pickup_time=estimated_pickup_time,
                created_at=now,
                updated_at=now,
            )
            db.add(order)
            db.flush()

            # Add order items
            for oic in order_items_to_create:
                db.add(FoodOrderItem(
                    order_item_id=uuid.uuid4(),
                    order_id=order.order_id,
                    **oic,
                ))

            # Initial status history
            db.add(OrderStatusHistory(
                history_id=uuid.uuid4(),
                order_id=order.order_id,
                from_status="NONE",
                to_status="PLACED",
                changed_by_user_id=user_id,
                note="Order submitted by student via campus portal (Pay on Pickup)",
            ))

            # Clear cart items and reset restaurant association
            db.query(CartItem).filter(CartItem.cart_id == cart.cart_id).delete()
            cart.restaurant_id = None

            db.commit()
            db.refresh(order)
            return order

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Order checkout transaction failed: {str(e)}",
            )

    @staticmethod
    def get_order_by_id(db: Session, order_id: uuid.UUID, current_user_id: uuid.UUID, role: str) -> FoodOrder:
        order = db.query(FoodOrder).filter(FoodOrder.order_id == order_id).first()
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

        # Security check: Student can only view own orders; Vendors can view their restaurant orders; Admins can view all
        if role != "ADMIN" and order.user_id != current_user_id:
            # Check if user is vendor for this restaurant
            membership = (
                db.query(VendorMembership)
                .filter(
                    VendorMembership.user_id == current_user_id,
                    VendorMembership.restaurant_id == order.restaurant_id,
                    VendorMembership.is_active == True,
                )
                .first()
            )
            if not membership:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied: You are not authorized to view this order",
                )

        return order

    @staticmethod
    def list_student_orders(db: Session, user_id: uuid.UUID, limit: int = 50, offset: int = 0) -> List[FoodOrder]:
        return (
            db.query(FoodOrder)
            .filter(FoodOrder.user_id == user_id)
            .order_by(FoodOrder.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )

    @classmethod
    def update_order_status(
        cls,
        db: Session,
        order_id: uuid.UUID,
        target_status: str,
        acting_user_id: uuid.UUID,
        role: str,
        note: Optional[str] = None,
    ) -> FoodOrder:
        order = db.query(FoodOrder).filter(FoodOrder.order_id == order_id).first()
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

        # Check vendor ownership if not admin
        if role != "ADMIN":
            membership = (
                db.query(VendorMembership)
                .filter(
                    VendorMembership.user_id == acting_user_id,
                    VendorMembership.restaurant_id == order.restaurant_id,
                    VendorMembership.is_active == True,
                )
                .first()
            )
            # Allow student to cancel only if status is still PLACED
            if not membership and order.user_id == acting_user_id and target_status == "CANCELLED":
                pass
            elif not membership:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied: You do not manage this restaurant",
                )

        # Enforce transition rules
        current_status = order.status
        allowed = ALLOWED_TRANSITIONS.get(current_status, [])
        if target_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid order status transition from '{current_status}' to '{target_status}'. Allowed: {allowed}",
            )

        # Require pickup code verification to complete
        if target_status == "COMPLETED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Orders can only be completed via secure pickup code verification at /orders/{order_id}/verify-pickup",
            )

        # If order is cancelled or rejected, restore inventory if tracked
        if target_status in ["CANCELLED", "REJECTED"]:
            order.payment_status = "CANCELLED"
            for oi in order.items:
                if oi.item_id:
                    item = db.query(MenuItem).filter(MenuItem.item_id == oi.item_id).first()
                    if item and item.inventory_count is not None:
                        item.inventory_count += oi.quantity

        order.status = target_status
        order.updated_at = datetime.now(timezone.utc)

        db.add(OrderStatusHistory(
            history_id=uuid.uuid4(),
            order_id=order.order_id,
            from_status=current_status,
            to_status=target_status,
            changed_by_user_id=acting_user_id,
            note=note or f"Status updated to {target_status}",
        ))

        db.commit()
        db.refresh(order)
        return order

    @classmethod
    def verify_and_complete_pickup(
        cls,
        db: Session,
        order_id: uuid.UUID,
        pickup_code: str,
        vendor_user_id: uuid.UUID,
        role: str,
    ) -> FoodOrder:
        """Securely verifies student's 6-digit pickup code and marks order COMPLETED."""
        order = db.query(FoodOrder).filter(FoodOrder.order_id == order_id).first()
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

        # Authorization: Must be assigned vendor or admin
        if role != "ADMIN":
            membership = (
                db.query(VendorMembership)
                .filter(
                    VendorMembership.user_id == vendor_user_id,
                    VendorMembership.restaurant_id == order.restaurant_id,
                    VendorMembership.is_active == True,
                )
                .first()
            )
            if not membership:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied: Only the authorized vendor can verify pickup for this restaurant",
                )

        if order.status == "COMPLETED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This order has already been picked up and completed",
            )

        if order.status != "READY":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot confirm pickup: Order status is currently '{order.status}'. Order must be READY.",
            )

        # Persistent, bounded failed-attempt protection (max 5 failed attempts locks verification)
        if getattr(order, "failed_pickup_attempts", 0) >= 5:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Maximum pickup verification attempts exceeded (5/5). Order pickup is locked for security. Please contact campus food administration.",
            )

        # Constant-time HMAC code verification
        is_valid = verify_pickup_code(pickup_code, str(order.order_id), order.pickup_verification_hash)
        if not is_valid:
            if hasattr(order, "failed_pickup_attempts"):
                order.failed_pickup_attempts = (order.failed_pickup_attempts or 0) + 1
                db.commit()
                db.refresh(order)
                attempts_left = max(0, 5 - order.failed_pickup_attempts)
            else:
                attempts_left = 0

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid pickup code. Verification failed. ({attempts_left} attempts remaining)",
            )

        now = datetime.now(timezone.utc)
        if hasattr(order, "failed_pickup_attempts"):
            order.failed_pickup_attempts = 0
        order.status = "COMPLETED"
        order.payment_status = "PAID_ON_PICKUP"
        order.pickup_verified_at = now
        order.updated_at = now

        db.add(OrderStatusHistory(
            history_id=uuid.uuid4(),
            order_id=order.order_id,
            from_status="READY",
            to_status="COMPLETED",
            changed_by_user_id=vendor_user_id,
            note=f"Pickup verified successfully with secure counter code. Marked COMPLETED and PAID_ON_PICKUP.",
        ))

        db.commit()
        db.refresh(order)
        return order

    @classmethod
    def unlock_order_pickup(cls, db: Session, order_id: uuid.UUID, admin_user_id: uuid.UUID) -> FoodOrder:
        """Securely unlocks order locked by brute-force protection and resets attempt counter."""
        order = db.query(FoodOrder).filter(FoodOrder.order_id == order_id).first()
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

        order.failed_pickup_attempts = 0
        now = datetime.now(timezone.utc)
        order.updated_at = now
        db.add(OrderStatusHistory(
            history_id=uuid.uuid4(),
            order_id=order.order_id,
            from_status=order.status,
            to_status=order.status,
            changed_by_user_id=admin_user_id,
            note="Order pickup verification unlocked by administrator. Failed attempts reset to 0.",
        ))
        db.commit()
        db.refresh(order)
        return order

    @classmethod
    def submit_review(
        cls,
        db: Session,
        user_id: uuid.UUID,
        order_id: uuid.UUID,
        rating: int,
        comment: Optional[str] = None,
    ) -> RestaurantReview:
        """Submit verified review for an eligible completed order."""
        if rating < 1 or rating > 5:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rating must be between 1 and 5 stars")

        order = db.query(FoodOrder).filter(FoodOrder.order_id == order_id).first()
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

        if order.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only review your own orders")

        if order.status != "COMPLETED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reviews are only permitted for successfully completed orders",
            )

        existing_review = db.query(RestaurantReview).filter(RestaurantReview.order_id == order_id).first()
        if existing_review:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You have already submitted a review for this order")

        review = RestaurantReview(
            review_id=uuid.uuid4(),
            restaurant_id=order.restaurant_id,
            order_id=order.order_id,
            user_id=user_id,
            rating=rating,
            comment=comment,
        )
        db.add(review)
        db.commit()
        db.refresh(review)

        # Recalculate restaurant rating
        RestaurantService.recalculate_restaurant_rating(db, order.restaurant_id)
        return review
