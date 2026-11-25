import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user, AuthenticatedUser
from app.services.cart_service import CartService
from app.schemas.cart import (
    CartResponse,
    CartItemAddRequest,
    CartItemUpdateRequest,
)

router = APIRouter()


@router.get("/", response_model=CartResponse, summary="Get current authenticated student's active cart")
def get_cart(
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CartService.get_cart_summary(db, current_user.user_id)


@router.post("/items", response_model=CartResponse, status_code=status.HTTP_201_CREATED, summary="Add item to cart")
def add_item_to_cart(
    req: CartItemAddRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CartService.add_item_to_cart(
        db=db,
        user_id=current_user.user_id,
        item_id=req.item_id,
        quantity=req.quantity,
        special_instructions=req.special_instructions,
    )


@router.put("/items/{cart_item_id}", response_model=CartResponse, summary="Update cart item quantity or instructions")
def update_cart_item(
    cart_item_id: uuid.UUID,
    req: CartItemUpdateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CartService.update_cart_item(
        db=db,
        user_id=current_user.user_id,
        cart_item_id=cart_item_id,
        quantity=req.quantity,
        special_instructions=req.special_instructions,
    )


@router.delete("/items/{cart_item_id}", response_model=CartResponse, summary="Remove item from cart")
def remove_cart_item(
    cart_item_id: uuid.UUID,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CartService.remove_cart_item(db, current_user.user_id, cart_item_id)


@router.delete("/", response_model=CartResponse, summary="Clear all items from active cart")
def clear_cart(
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CartService.clear_cart(db, current_user.user_id)
