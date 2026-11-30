import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user, AuthenticatedUser, require_role
from app.services.order_service import OrderService
from app.schemas.order import (
    CheckoutRequest,
    OrderResponse,
    OrderDetailResponse,
    OrderStatusUpdateRequest,
    PickupVerificationRequest,
    PickupVerificationResponse,
)
from app.schemas.review import ReviewCreate, ReviewResponse

router = APIRouter()


@router.post("/checkout", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, summary="Checkout cart and place Food order (Pay on Pickup)")
def checkout(
    req: CheckoutRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return OrderService.checkout_cart(
        db=db,
        user_id=current_user.user_id,
        special_instructions=req.special_instructions,
        idempotency_key=req.idempotency_key,
        payment_method=req.payment_method,
    )


@router.get("/", response_model=List[OrderResponse], summary="List orders placed by authenticated student")
@router.get("/my-orders", response_model=List[OrderResponse], summary="List orders placed by authenticated student (alias)")
def list_my_orders(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return OrderService.list_student_orders(db, current_user.user_id, limit=limit, offset=offset)


@router.get("/{order_id}", response_model=OrderDetailResponse, summary="Get order details, pickup code and status history")
def get_order_detail(
    order_id: uuid.UUID,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return OrderService.get_order_by_id(db, order_id, current_user.user_id, current_user.role)


@router.post("/{order_id}/cancel", response_model=OrderResponse, summary="Cancel an order (only permitted while status is PLACED)")
def cancel_order(
    order_id: uuid.UUID,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return OrderService.update_order_status(
        db=db,
        order_id=order_id,
        target_status="CANCELLED",
        acting_user_id=current_user.user_id,
        role=current_user.role,
        note="Order cancelled by student prior to restaurant acceptance",
    )


@router.post("/{order_id}/status", response_model=OrderResponse, summary="Update order lifecycle status (Vendor or Admin)")
def update_status(
    order_id: uuid.UUID,
    req: OrderStatusUpdateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return OrderService.update_order_status(
        db=db,
        order_id=order_id,
        target_status=req.status,
        acting_user_id=current_user.user_id,
        role=current_user.role,
        note=req.note,
    )


@router.post("/{order_id}/verify-pickup", response_model=PickupVerificationResponse, summary="Securely verify student pickup code and mark order COMPLETED (Vendor/Admin)")
def verify_pickup(
    order_id: uuid.UUID,
    req: PickupVerificationRequest,
    current_user: AuthenticatedUser = Depends(require_role(["VENDOR", "ADMIN"])),
    db: Session = Depends(get_db),
):
    order = OrderService.verify_and_complete_pickup(
        db=db,
        order_id=order_id,
        pickup_code=req.pickup_code,
        vendor_user_id=current_user.user_id,
        role=current_user.role,
    )
    return PickupVerificationResponse(
        success=True,
        message="Pickup code successfully verified. Order completed.",
        order_id=order.order_id,
        order_number=order.order_number,
        verified_at=order.pickup_verified_at,
        status=order.status,
    )


@router.post("/{order_id}/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED, summary="Submit review for an eligible completed order")
def submit_review(
    order_id: uuid.UUID,
    req: ReviewCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return OrderService.submit_review(
        db=db,
        user_id=current_user.user_id,
        order_id=order_id,
        rating=req.rating,
        comment=req.comment,
    )
