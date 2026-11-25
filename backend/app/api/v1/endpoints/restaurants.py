import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.restaurant_service import RestaurantService
from app.schemas.restaurant import RestaurantResponse, RestaurantDetailResponse
from app.schemas.menu import MenuCategoryResponse
from app.schemas.review import ReviewResponse
from app.models.review import RestaurantReview

router = APIRouter()


@router.get("/", response_model=List[RestaurantResponse], summary="List and search approved campus restaurants")
def list_restaurants(
    search: Optional[str] = Query(None, description="Search by restaurant name, description, or menu item"),
    cuisine: Optional[str] = Query(None, description="Filter by cuisine (e.g., Indian, Italian, Healthy)"),
    dietary: Optional[str] = Query(None, description="Filter by dietary type (VEG, NON_VEG, VEGAN, ANY)"),
    category: Optional[str] = Query(None, description="Filter by location (INSIDE_CAMPUS or OUTSIDE_CAMPUS)"),
    max_prep_time: Optional[int] = Query(None, description="Filter by maximum preparation time (minutes)"),
    stop_id: Optional[uuid.UUID] = Query(None, description="Filter by adjacent transit stop UUID"),
    sort_by: Optional[str] = Query(None, description="Sort by: distance, rating, prep_time, name"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return RestaurantService.list_restaurants(
        db=db,
        search=search,
        cuisine_type=cuisine,
        dietary_type=dietary,
        category=category,
        max_prep_time=max_prep_time,
        stop_id=stop_id,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )


@router.get("/{restaurant_id}", response_model=RestaurantDetailResponse, summary="Get restaurant details, operating hours and stop connections")
def get_restaurant(restaurant_id: str, db: Session = Depends(get_db)):
    restaurant = RestaurantService.get_restaurant_by_id_or_slug(db, restaurant_id)
    return restaurant


@router.get("/slug/{slug}", response_model=RestaurantDetailResponse, summary="Get restaurant details by slug")
def get_restaurant_by_slug(slug: str, db: Session = Depends(get_db)):
    restaurant = RestaurantService.get_restaurant_by_slug(db, slug)
    return restaurant


@router.get("/{restaurant_id}/menu", response_model=List[MenuCategoryResponse], summary="Get full active menu for a restaurant organized by category")
def get_restaurant_menu(restaurant_id: str, db: Session = Depends(get_db)):
    return RestaurantService.get_restaurant_menu(db, restaurant_id)


@router.get("/{restaurant_id}/reviews", response_model=List[ReviewResponse], summary="List verified reviews for a restaurant")
def list_restaurant_reviews(
    restaurant_id: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    restaurant = RestaurantService.get_restaurant_by_id_or_slug(db, restaurant_id)
    return (
        db.query(RestaurantReview)
        .filter(RestaurantReview.restaurant_id == restaurant.restaurant_id)
        .order_by(RestaurantReview.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
