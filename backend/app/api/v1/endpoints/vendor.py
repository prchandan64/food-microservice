import uuid
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user, AuthenticatedUser
from app.services.vendor_service import VendorService
from app.schemas.restaurant import RestaurantResponse, RestaurantUpdate
from app.schemas.menu import (
    MenuCategoryCreate,
    MenuCategoryUpdate,
    MenuCategoryResponse,
    MenuItemCreate,
    MenuItemUpdate,
    MenuItemResponse,
)
from app.schemas.order import OrderResponse
from app.schemas.application import (
    RestaurantApplicationCreate,
    RestaurantApplicationResponse,
)

router = APIRouter()


@router.post("/apply", response_model=RestaurantApplicationResponse, status_code=status.HTTP_201_CREATED, summary="Submit application to open a campus food stall")
def apply_for_restaurant(
    req: RestaurantApplicationCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.submit_application(
        db=db,
        applicant_user_id=current_user.user_id,
        applicant_name=current_user.full_name,
        applicant_email=current_user.email,
        restaurant_name=req.restaurant_name,
        cuisine_type=req.cuisine_type,
        description=req.description,
        location=req.location,
        contact_phone=req.contact_phone,
    )


@router.get("/applications", response_model=List[RestaurantApplicationResponse], summary="List applications submitted by current user")
def list_my_applications(
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.list_user_applications(db, current_user.user_id)


@router.get("/restaurants", response_model=List[RestaurantResponse], summary="List restaurants managed by authenticated vendor")
def get_my_restaurants(
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.get_vendor_restaurants(db, current_user.user_id, current_user.role)


@router.put("/restaurants/{restaurant_id}", response_model=RestaurantResponse, summary="Update restaurant profile and preparation time")
def update_restaurant_profile(
    restaurant_id: uuid.UUID,
    req: RestaurantUpdate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.update_restaurant_profile(
        db=db,
        restaurant_id=restaurant_id,
        data=req,
        user_id=current_user.user_id,
        role=current_user.role,
    )


# Menu Categories
@router.post("/restaurants/{restaurant_id}/categories", response_model=MenuCategoryResponse, status_code=status.HTTP_201_CREATED, summary="Create menu category")
def create_category(
    restaurant_id: uuid.UUID,
    req: MenuCategoryCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.create_category(
        db=db,
        restaurant_id=restaurant_id,
        data=req,
        user_id=current_user.user_id,
        role=current_user.role,
    )


@router.put("/categories/{category_id}", response_model=MenuCategoryResponse, summary="Update menu category")
def update_category(
    category_id: uuid.UUID,
    req: MenuCategoryUpdate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.update_category(
        db=db,
        category_id=category_id,
        data=req,
        user_id=current_user.user_id,
        role=current_user.role,
    )


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete menu category")
def delete_category(
    category_id: uuid.UUID,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    VendorService.delete_category(db, category_id, current_user.user_id, current_user.role)
    return None


# Menu Items
@router.post("/restaurants/{restaurant_id}/items", response_model=MenuItemResponse, status_code=status.HTTP_201_CREATED, summary="Create menu item")
def create_menu_item(
    restaurant_id: uuid.UUID,
    req: MenuItemCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.create_menu_item(
        db=db,
        restaurant_id=restaurant_id,
        data=req,
        user_id=current_user.user_id,
        role=current_user.role,
    )


@router.put("/items/{item_id}", response_model=MenuItemResponse, summary="Update menu item (pricing, availability, inventory)")
def update_menu_item(
    item_id: uuid.UUID,
    req: MenuItemUpdate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.update_menu_item(
        db=db,
        item_id=item_id,
        data=req,
        user_id=current_user.user_id,
        role=current_user.role,
    )


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete menu item")
def delete_menu_item(
    item_id: uuid.UUID,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    VendorService.delete_menu_item(db, item_id, current_user.user_id, current_user.role)
    return None


# Orders & Analytics
@router.get("/restaurants/{restaurant_id}/orders", response_model=List[OrderResponse], summary="List incoming orders for managed restaurant")
def list_restaurant_orders(
    restaurant_id: uuid.UUID,
    status: Optional[str] = Query(None, description="Filter by status (PLACED, ACCEPTED, PREPARING, READY, COMPLETED)"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.list_restaurant_orders(
        db=db,
        restaurant_id=restaurant_id,
        user_id=current_user.user_id,
        role=current_user.role,
        status_filter=status,
        limit=limit,
        offset=offset,
    )


@router.get("/restaurants/{restaurant_id}/sales-summary", summary="Get sales summary metrics for managed restaurant")
def get_sales_summary(
    restaurant_id: uuid.UUID,
    current_user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return VendorService.get_restaurant_sales_summary(
        db=db,
        restaurant_id=restaurant_id,
        user_id=current_user.user_id,
        role=current_user.role,
    )
