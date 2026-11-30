import uuid
from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.restaurant import Restaurant
from app.models.menu import MenuItem


def test_health_and_root_endpoints(client: TestClient):
    res_root = client.get("/")
    assert res_root.status_code == 200
    assert "Food Microservice" in res_root.json()["service"]

    res_health = client.get("/health")
    assert res_health.status_code == 200
    data = res_health.json()
    assert data["status"] == "UP"
    assert data["tables_count"] == 13

    res_live = client.get("/health/liveness")
    assert res_live.status_code == 200
    assert res_live.json()["status"] == "ALIVE"

    res_ready = client.get("/health/readiness")
    assert res_ready.status_code == 200
    assert res_ready.json()["status"] == "READY"


def test_list_restaurants_and_filters(client: TestClient):
    res = client.get("/api/v1/food/restaurants/")
    assert res.status_code == 200
    restaurants = res.json()
    assert len(restaurants) >= 4
    assert any("Vidyashilp" in r["name"] or "Annapoorna" in r["name"] or "Canteen" in r["name"] for r in restaurants)

    # Filter by cuisine
    res_cuisine = client.get("/api/v1/food/restaurants/?cuisine=South Indian")
    assert res_cuisine.status_code == 200
    assert all("South Indian" in r["cuisine_type"] for r in res_cuisine.json())

    # Search keyword
    res_search = client.get("/api/v1/food/restaurants/?search=Canteen")
    assert res_search.status_code == 200
    assert any("Canteen" in r["name"] for r in res_search.json())


def test_restaurant_detail_and_menu(client: TestClient, db: Session):
    restaurant = db.query(Restaurant).first()
    assert restaurant is not None

    res_detail = client.get(f"/api/v1/food/restaurants/{restaurant.restaurant_id}")
    assert res_detail.status_code == 200
    assert res_detail.json()["name"] == restaurant.name

    res_menu = client.get(f"/api/v1/food/restaurants/{restaurant.restaurant_id}/menu")
    assert res_menu.status_code == 200
    categories = res_menu.json()
    assert len(categories) > 0
    assert len(categories[0]["items"]) > 0


def test_student_cart_crud_and_single_restaurant_rule(client: TestClient, student_token: str, db: Session):
    headers = {"Authorization": f"Bearer {student_token}"}

    # 1. Clear cart initially
    res_clear = client.delete("/api/v1/food/cart/", headers=headers)
    assert res_clear.status_code == 200
    assert res_clear.json()["total_items_count"] == 0

    # Retrieve 2 items from restaurant 1
    items_r1 = db.query(MenuItem).filter(MenuItem.restaurant_id == uuid.UUID("a1111111-1111-4111-b111-111111111111")).all()
    assert len(items_r1) >= 2

    # 2. Add item 1
    res_add1 = client.post(
        "/api/v1/food/cart/items",
        json={"item_id": str(items_r1[0].item_id), "quantity": 2, "special_instructions": "Make it spicy"},
        headers=headers,
    )
    assert res_add1.status_code == 201
    cart_data = res_add1.json()
    assert cart_data["total_items_count"] == 2
    assert cart_data["items"][0]["special_instructions"] == "Make it spicy"

    # 3. Update quantity
    cart_item_id = cart_data["items"][0]["cart_item_id"]
    res_update = client.put(
        f"/api/v1/food/cart/items/{cart_item_id}",
        json={"quantity": 3},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert res_update.json()["total_items_count"] == 3

    # 4. Attempt to add item from Restaurant 2 (Single-restaurant cart validation)
    item_r2 = db.query(MenuItem).filter(MenuItem.restaurant_id == uuid.UUID("a2222222-2222-4222-b222-222222222222")).first()
    assert item_r2 is not None

    res_add_conflict = client.post(
        "/api/v1/food/cart/items",
        json={"item_id": str(item_r2.item_id), "quantity": 1},
        headers=headers,
    )
    assert res_add_conflict.status_code == 400
    assert "already contains items" in res_add_conflict.json()["detail"]


def test_checkout_and_order_flow(client: TestClient, student_token: str, db: Session):
    headers = {"Authorization": f"Bearer {student_token}"}

    # Add item to cart
    item = db.query(MenuItem).filter(MenuItem.is_available == True).first()
    client.delete("/api/v1/food/cart/", headers=headers)
    client.post(
        "/api/v1/food/cart/items",
        json={"item_id": str(item.item_id), "quantity": 2},
        headers=headers,
    )

    # Checkout
    res_checkout = client.post(
        "/api/v1/food/orders/checkout",
        json={"special_instructions": "Less oil please", "payment_method": "PAY_ON_PICKUP"},
        headers=headers,
    )
    assert res_checkout.status_code == 201
    order = res_checkout.json()
    assert order["status"] == "PLACED"
    assert order["order_number"].startswith("FD-2026-")
    assert len(order["pickup_code"]) == 6
    assert order["payment_method"] == "PAY_ON_PICKUP"
    assert order["payment_status"] == "PENDING"
    assert len(order["items"]) == 1

    # Verify cart is empty after checkout
    res_cart = client.get("/api/v1/food/cart/", headers=headers)
    assert res_cart.json()["total_items_count"] == 0

    # List orders
    res_orders = client.get("/api/v1/food/orders/", headers=headers)
    assert res_orders.status_code == 200
    assert any(o["order_id"] == order["order_id"] for o in res_orders.json())

    # Order detail & status history
    res_detail = client.get(f"/api/v1/food/orders/{order['order_id']}", headers=headers)
    assert res_detail.status_code == 200
    detail = res_detail.json()
    assert len(detail["status_history"]) >= 1
    assert detail["status_history"][0]["to_status"] == "PLACED"

    # Cancel order while PLACED
    res_cancel = client.post(f"/api/v1/food/orders/{order['order_id']}/cancel", headers=headers)
    assert res_cancel.status_code == 200
    assert res_cancel.json()["status"] == "CANCELLED"


def test_recommendations_api_endpoints(client: TestClient, student_token: str):
    headers = {"Authorization": f"Bearer {student_token}"}

    # 1. POST /api/v1/food/recommendations/ with criteria
    payload = {
        "dietary_preference": "VEG",
        "cuisine_preference": "South Indian",
        "max_budget": 120.0,
        "max_prep_time_minutes": 25,
    }
    res_post = client.post("/api/v1/food/recommendations/", json=payload, headers=headers)
    assert res_post.status_code == 200
    data_post = res_post.json()
    assert "total_recommendations" in data_post
    assert "algorithm" in data_post
    assert "recommendations" in data_post
    assert data_post["total_recommendations"] > 0
    first_rec = data_post["recommendations"][0]
    assert "restaurant" in first_rec
    assert "overall_score" in first_rec
    assert "reasons" in first_rec
    assert "suggested_items" in first_rec
    assert 0.0 <= first_rec["overall_score"] <= 100.0
    assert len(first_rec["reasons"]) > 0

    # 2. GET /api/v1/food/recommendations/ with query params
    res_get = client.get(
        "/api/v1/food/recommendations/?dietary=VEG&max_budget=80&limit=5",
        headers=headers,
    )
    assert res_get.status_code == 200
    data_get = res_get.json()
    assert len(data_get["recommendations"]) <= 5

    # 3. Unauthorized access check (Requires Bearer token)
    res_unauth = client.get("/api/v1/food/recommendations/")
    assert res_unauth.status_code in (401, 403)

