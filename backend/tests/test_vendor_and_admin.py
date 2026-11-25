import uuid
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.restaurant import Restaurant, RestaurantApplication, VendorMembership


def test_vendor_application_and_admin_approval(client: TestClient, vendor_token: str, admin_token: str, db: Session):
    vendor_headers = {"Authorization": f"Bearer {vendor_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 1. Vendor submits application
    res_apply = client.post(
        "/api/v1/food/vendor/apply",
        json={
            "restaurant_name": "Taco Campus Express",
            "cuisine_type": "Mexican",
            "description": "Authentic campus tacos and nachos",
            "location": "North Dorm Pavilion",
            "contact_phone": "+91 80 5555 1234",
        },
        headers=vendor_headers,
    )
    assert res_apply.status_code == 201
    app_data = res_apply.json()
    application_id = app_data["application_id"]
    assert app_data["status"] == "PENDING"

    # 2. Admin lists applications
    res_list = client.get("/api/v1/food/admin/applications", headers=admin_headers)
    assert res_list.status_code == 200
    assert any(a["application_id"] == application_id for a in res_list.json())

    # 3. Admin approves application
    res_approve = client.post(
        f"/api/v1/food/admin/applications/{application_id}/review",
        json={"decision": "APPROVED", "admin_notes": "Meets food safety standards"},
        headers=admin_headers,
    )
    assert res_approve.status_code == 200
    approved_app = res_approve.json()
    assert approved_app["status"] == "APPROVED"
    assert approved_app["created_restaurant_id"] is not None

    # Verify restaurant exists in database
    new_rest_id = uuid.UUID(approved_app["created_restaurant_id"])
    created_restaurant = db.query(Restaurant).filter(Restaurant.restaurant_id == new_rest_id).first()
    assert created_restaurant is not None
    assert created_restaurant.name == "Taco Campus Express"

    # Verify vendor membership created
    membership = db.query(VendorMembership).filter(
        VendorMembership.restaurant_id == new_rest_id,
        VendorMembership.role == "OWNER",
    ).first()
    assert membership is not None


def test_vendor_menu_crud_and_stock(client: TestClient, admin_token: str, db: Session):
    headers = {"Authorization": f"Bearer {admin_token}"}
    restaurant_id = "a1111111-1111-4111-b111-111111111111"

    # 1. Create Category
    res_cat = client.post(
        f"/api/v1/food/vendor/restaurants/{restaurant_id}/categories",
        json={"name": "Chef Specials", "display_order": 99},
        headers=headers,
    )
    assert res_cat.status_code == 201
    cat_data = res_cat.json()
    category_id = cat_data["category_id"]

    # 2. Create Menu Item
    res_item = client.post(
        f"/api/v1/food/vendor/restaurants/{restaurant_id}/items",
        json={
            "category_id": category_id,
            "name": "Special Masala Chai",
            "price": 25.00,
            "dietary_type": "VEG",
            "preparation_time_minutes": 5,
            "inventory_count": 100,
        },
        headers=headers,
    )
    assert res_item.status_code == 201
    item_data = res_item.json()
    assert item_data["name"] == "Special Masala Chai"
    item_id = item_data["item_id"]

    # 3. Toggle availability
    res_update = client.put(
        f"/api/v1/food/vendor/items/{item_id}",
        json={"is_available": False},
        headers=headers,
    )
    assert res_update.status_code == 200
    assert res_update.json()["is_available"] is False

    # 4. Sales summary
    res_sales = client.get(
        f"/api/v1/food/vendor/restaurants/{restaurant_id}/sales-summary",
        headers=headers,
    )
    assert res_sales.status_code == 200
    assert "total_orders" in res_sales.json()


def test_admin_platform_overview(client: TestClient, admin_token: str):
    headers = {"Authorization": f"Bearer {admin_token}"}
    res = client.get("/api/v1/food/admin/overview", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert "total_restaurants" in data
    assert "active_restaurants" in data
    assert "total_orders" in data
    assert "total_revenue" in data
