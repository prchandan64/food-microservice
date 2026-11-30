import uuid
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.menu import MenuItem
from app.models.restaurant import RestaurantBusStopAssociation


def test_transit_stops_endpoint_and_failure_isolation(client: TestClient, student_token: str, db: Session):
    headers = {"Authorization": f"Bearer {student_token}"}

    # 1. Integration endpoint /transit-stops
    res_stops = client.get("/api/v1/food/integration/transit-stops")
    assert res_stops.status_code == 200
    data = res_stops.json()
    assert "status" in data
    # Either AVAILABLE, UNAVAILABLE, or FALLBACK_STANDALONE with graceful degradation, never 500 error!
    assert data["status"] in ["AVAILABLE", "UNAVAILABLE", "FALLBACK_STANDALONE"]

    # 2. Restaurants near stop
    stop_assoc = db.query(RestaurantBusStopAssociation).first()
    assert stop_assoc is not None
    res_near = client.get(f"/api/v1/food/integration/stops/{stop_assoc.stop_id}/restaurants")
    assert res_near.status_code == 200
    assert len(res_near.json()) >= 1
    assert any(r["restaurant_id"] == str(stop_assoc.restaurant_id) for r in res_near.json())

    # 3. FAILURE ISOLATION TEST: Simulate complete Transportation service outage
    with patch("app.integrations.transportation_client.TransportationClient.get_transit_stops") as mock_transit:
        mock_transit.return_value = {
            "status": "UNAVAILABLE",
            "source_url": "http://transportation-backend:8000/api/v1/transport/stops",
            "stops": [],
            "count": 0,
            "error": "Connection refused - Transportation backend offline",
        }

        # Food health must remain UP and ALIVE
        res_health = client.get("/health")
        assert res_health.status_code == 200
        assert res_health.json()["status"] == "UP"

        # Food restaurants browsing must remain fully functional
        res_restaurants = client.get("/api/v1/food/restaurants/")
        assert res_restaurants.status_code == 200
        assert len(res_restaurants.json()) > 0

        # Food Cart & Checkout must remain fully functional during Transportation outage
        item = db.query(MenuItem).filter(MenuItem.is_available == True).first()
        client.delete("/api/v1/food/cart/", headers=headers)
        client.post(
            "/api/v1/food/cart/items",
            json={"item_id": str(item.item_id), "quantity": 1},
            headers=headers,
        )
        res_checkout = client.post(
            "/api/v1/food/orders/checkout",
            json={"payment_method": "PAY_ON_PICKUP"},
            headers=headers,
        )
        assert res_checkout.status_code == 201
        assert res_checkout.json()["status"] == "PLACED"
