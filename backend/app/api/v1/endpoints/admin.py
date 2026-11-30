import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user, require_role, AuthenticatedUser
from app.services.admin_service import AdminService
from app.schemas.application import (
    RestaurantApplicationReview,
    RestaurantApplicationResponse,
)
from app.schemas.restaurant import RestaurantResponse

router = APIRouter()


@router.get("/applications", response_model=List[RestaurantApplicationResponse], summary="List all restaurant applications (Admin only)")
def list_applications(
    status: Optional[str] = Query(None, description="PENDING, APPROVED, REJECTED, or ALL"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: AuthenticatedUser = Depends(require_role(["ADMIN"])),
    db: Session = Depends(get_db),
):
    return AdminService.list_applications(db, status_filter=status, limit=limit, offset=offset)


@router.post("/applications/{application_id}/review", response_model=RestaurantApplicationResponse, summary="Approve or reject restaurant application (Admin only)")
def review_application(
    application_id: uuid.UUID,
    req: RestaurantApplicationReview,
    current_user: AuthenticatedUser = Depends(require_role(["ADMIN"])),
    db: Session = Depends(get_db),
):
    return AdminService.review_application(
        db=db,
        application_id=application_id,
        decision=req.decision,
        admin_user_id=current_user.user_id,
        admin_notes=req.admin_notes,
    )


@router.put("/restaurants/{restaurant_id}/status", response_model=RestaurantResponse, summary="Toggle restaurant active status (Admin only)")
def toggle_restaurant_status(
    restaurant_id: uuid.UUID,
    is_active: bool = Query(...),
    current_user: AuthenticatedUser = Depends(require_role(["ADMIN"])),
    db: Session = Depends(get_db),
):
    return AdminService.toggle_restaurant_status(db, restaurant_id, is_active)


@router.post("/restaurants/{restaurant_id}/vendors", summary="Assign vendor user to restaurant (Admin only)")
def assign_vendor(
    restaurant_id: uuid.UUID,
    user_id: uuid.UUID = Query(...),
    role: str = Query("OWNER"),
    current_user: AuthenticatedUser = Depends(require_role(["ADMIN"])),
    db: Session = Depends(get_db),
):
    membership = AdminService.assign_vendor(db, restaurant_id, user_id, role)
    return {
        "success": True,
        "membership_id": membership.membership_id,
        "restaurant_id": membership.restaurant_id,
        "user_id": membership.user_id,
        "role": membership.role,
    }


@router.get("/overview", summary="Get global Food microservice operational metrics (Admin only)")
def get_overview(
    current_user: AuthenticatedUser = Depends(require_role(["ADMIN"])),
    db: Session = Depends(get_db),
):
    return AdminService.get_food_platform_overview(db)


@router.post("/orders/{order_id}/unlock", summary="Unlock locked order and reset pickup verification attempts (Admin only)")
def unlock_order_pickup(
    order_id: uuid.UUID,
    current_user: AuthenticatedUser = Depends(require_role(["ADMIN"])),
    db: Session = Depends(get_db),
):
    """Securely unlock an order locked by brute-force protection and reset failed attempt counter."""
    from app.services.order_service import OrderService
    order = OrderService.unlock_order_pickup(db=db, order_id=order_id, admin_user_id=current_user.user_id)
    return {
        "success": True,
        "message": f"Order {order.order_number} successfully unlocked. Failed pickup verification attempts reset to 0.",
        "order_id": order.order_id,
        "order_number": order.order_number,
        "failed_pickup_attempts": order.failed_pickup_attempts,
        "status": order.status,
    }

