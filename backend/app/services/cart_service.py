import uuid
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.cart import Cart, CartItem
from app.models.menu import MenuItem
from app.models.restaurant import Restaurant
from app.schemas.cart import CartResponse, CartItemResponse
from app.schemas.menu import MenuItemResponse


CAMPUS_TAX_RATE = Decimal("0.05")       # 5% Campus GST / Food Service Tax
CAMPUS_PACKAGING_FEE = Decimal("5.00")   # ₹5.00 eco-friendly packaging fee per order


class CartService:

    @staticmethod
    def get_or_create_cart(db: Session, user_id: uuid.UUID) -> Cart:
        """Find or atomically initialize cart for authenticated student."""
        cart = db.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart:
            cart = Cart(
                cart_id=uuid.uuid4(),
                user_id=user_id,
                restaurant_id=None,
            )
            db.add(cart)
            db.commit()
            db.refresh(cart)
        return cart

    @staticmethod
    def build_cart_response(cart: Cart) -> CartResponse:
        """Calculate exact monetary breakdown using Decimal precision."""
        items_responses = []
        subtotal = Decimal("0.00")
        total_items_count = 0

        for ci in cart.items:
            unit_price = ci.item.price if ci.item else Decimal("0.00")
            item_subtotal = (unit_price * ci.quantity).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            subtotal += item_subtotal
            total_items_count += ci.quantity

            item_resp = MenuItemResponse.model_validate(ci.item) if ci.item else None
            items_responses.append(
                CartItemResponse(
                    cart_item_id=ci.cart_item_id,
                    item_id=ci.item_id,
                    quantity=ci.quantity,
                    special_instructions=ci.special_instructions,
                    item=item_resp,
                    subtotal=item_subtotal,
                )
            )

        if total_items_count > 0:
            tax_amount = (subtotal * CAMPUS_TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            fee_amount = CAMPUS_PACKAGING_FEE.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            total_amount = (subtotal + tax_amount + fee_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        else:
            tax_amount = Decimal("0.00")
            fee_amount = Decimal("0.00")
            total_amount = Decimal("0.00")

        restaurant_name = cart.restaurant.name if cart.restaurant else None

        return CartResponse(
            cart_id=cart.cart_id,
            user_id=cart.user_id,
            restaurant_id=cart.restaurant_id,
            restaurant_name=restaurant_name,
            items=items_responses,
            subtotal_amount=subtotal,
            tax_amount=tax_amount,
            fee_amount=fee_amount,
            total_amount=total_amount,
            total_items_count=total_items_count,
            updated_at=cart.updated_at or datetime.utcnow(),
        )

    @classmethod
    def get_cart_summary(cls, db: Session, user_id: uuid.UUID) -> CartResponse:
        cart = cls.get_or_create_cart(db, user_id)
        return cls.build_cart_response(cart)

    @classmethod
    def add_item_to_cart(
        cls,
        db: Session,
        user_id: uuid.UUID,
        item_id: uuid.UUID,
        quantity: int = 1,
        special_instructions: Optional[str] = None,
    ) -> CartResponse:
        if quantity <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quantity must be at least 1")

        # Validate item exists and is available
        item = db.query(MenuItem).filter(MenuItem.item_id == item_id).first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu item not found")

        if not item.is_available:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"'{item.name}' is currently unavailable")

        # Check inventory if tracked
        if item.inventory_count is not None and item.inventory_count < quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {item.inventory_count} units of '{item.name}' currently in stock",
            )

        cart = cls.get_or_create_cart(db, user_id)

        # Single-restaurant cart validation
        if cart.restaurant_id is not None and cart.restaurant_id != item.restaurant_id and len(cart.items) > 0:
            existing_restaurant = db.query(Restaurant).filter(Restaurant.restaurant_id == cart.restaurant_id).first()
            existing_name = existing_restaurant.name if existing_restaurant else "another restaurant"
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Your cart already contains items from {existing_name}. Please clear your cart or finish checkout before adding items from another restaurant.",
            )

        cart.restaurant_id = item.restaurant_id

        # Check if item is already in cart
        existing_ci = db.query(CartItem).filter(
            CartItem.cart_id == cart.cart_id,
            CartItem.item_id == item_id,
        ).first()

        if existing_ci:
            new_qty = existing_ci.quantity + quantity
            if item.inventory_count is not None and item.inventory_count < new_qty:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot add {quantity} more; only {item.inventory_count} available",
                )
            existing_ci.quantity = new_qty
            if special_instructions:
                existing_ci.special_instructions = special_instructions
        else:
            new_ci = CartItem(
                cart_item_id=uuid.uuid4(),
                cart_id=cart.cart_id,
                item_id=item_id,
                quantity=quantity,
                special_instructions=special_instructions,
            )
            db.add(new_ci)

        db.commit()
        db.refresh(cart)
        return cls.build_cart_response(cart)

    @classmethod
    def update_cart_item(
        cls,
        db: Session,
        user_id: uuid.UUID,
        cart_item_id: uuid.UUID,
        quantity: int,
        special_instructions: Optional[str] = None,
    ) -> CartResponse:
        cart = cls.get_or_create_cart(db, user_id)
        ci = db.query(CartItem).filter(
            CartItem.cart_item_id == cart_item_id,
            CartItem.cart_id == cart.cart_id,
        ).first()

        if not ci:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")

        if quantity <= 0:
            db.delete(ci)
            db.commit()
            db.refresh(cart)
            if len(cart.items) == 0:
                cart.restaurant_id = None
                db.commit()
                db.refresh(cart)
            return cls.build_cart_response(cart)

        # Check inventory if tracked
        if ci.item and ci.item.inventory_count is not None and ci.item.inventory_count < quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {ci.item.inventory_count} units available",
            )

        ci.quantity = quantity
        if special_instructions is not None:
            ci.special_instructions = special_instructions

        db.commit()
        db.refresh(cart)
        return cls.build_cart_response(cart)

    @classmethod
    def remove_cart_item(cls, db: Session, user_id: uuid.UUID, cart_item_id: uuid.UUID) -> CartResponse:
        return cls.update_cart_item(db, user_id, cart_item_id, quantity=0)

    @classmethod
    def clear_cart(cls, db: Session, user_id: uuid.UUID) -> CartResponse:
        cart = cls.get_or_create_cart(db, user_id)
        db.query(CartItem).filter(CartItem.cart_id == cart.cart_id).delete()
        cart.restaurant_id = None
        db.commit()
        db.refresh(cart)
        return cls.build_cart_response(cart)
