import uuid
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.integrations.transportation_client import TransportationClient
from app.models.restaurant import Restaurant, RestaurantBusStopAssociation
from app.schemas.restaurant import RestaurantResponse, StopAssociationSchema

router = APIRouter()


@router.get("/transit-stops", summary="Retrieve live campus transit bus stops from Transportation microservice REST API")
async def get_transit_stops():
    """Queries live Transportation microservice /api/v1/transport/stops.
    If Transportation microservice is unreachable, returns graceful degradation status
    without crashing or breaking the Food microservice.
    """
    return await TransportationClient.get_transit_stops()


@router.get("/stops/{stop_id}/restaurants", response_model=List[RestaurantResponse], summary="List restaurants associated with a selected bus stop")
def get_restaurants_near_stop(
    stop_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Retrieve restaurants linked to a specific transit stop for seamless pickup planning."""
    restaurants = (
        db.query(Restaurant)
        .join(RestaurantBusStopAssociation, RestaurantBusStopAssociation.restaurant_id == Restaurant.restaurant_id)
        .filter(
            RestaurantBusStopAssociation.stop_id == stop_id,
            Restaurant.is_active == True,
            Restaurant.is_approved == True,
        )
        .order_by(RestaurantBusStopAssociation.walking_time_minutes.asc(), Restaurant.rating.desc())
        .limit(limit)
        .all()
    )
    return restaurants


@router.get("/restaurants/{restaurant_id}/stops", response_model=List[StopAssociationSchema], summary="List bus stops associated with a restaurant")
def get_stops_for_restaurant(
    restaurant_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    return (
        db.query(RestaurantBusStopAssociation)
        .filter(RestaurantBusStopAssociation.restaurant_id == restaurant_id)
        .order_by(RestaurantBusStopAssociation.walking_time_minutes.asc())
        .all()
    )
