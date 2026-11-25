import uuid
from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.menu import MenuItem
from app.models.order import FoodOrder


def test_pickup_verification_and_lifecycle(
    client: TestClient,
    student_token: str,
    admin_token: str,
    db: Session,
):
    student_headers = {"Authorization": f"Bearer {student_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 1. Student places order
    item = db.query(MenuItem).filter(MenuItem.is_available == True).first()
    client.delete("/api/v1/food/cart/", headers=student_headers)
    client.post(
        "/api/v1/food/cart/items",
        json={"item_id": str(item.item_id), "quantity": 1},
        headers=student_headers,
    )
    res_order = client.post("/api/v1/food/orders/checkout", json={}, headers=student_headers)
    assert res_order.status_code == 201
    order_data = res_order.json()
    order_id = order_data["order_id"]
    pickup_code = order_data["pickup_code"]
    assert order_data["status"] == "PLACED"

    # 2. Attempt to verify pickup prematurely (while order is still PLACED) -> REJECTED
    res_premature = client.post(
        f"/api/v1/food/orders/{order_id}/verify-pickup",
        json={"pickup_code": pickup_code},
        headers=admin_headers,
    )
    assert res_premature.status_code == 400
    assert "must be READY" in res_premature.json()["detail"]

    # 3. Transition: PLACED -> ACCEPTED -> PREPARING -> READY
    client.post(f"/api/v1/food/orders/{order_id}/status", json={"status": "ACCEPTED"}, headers=admin_headers)
    client.post(f"/api/v1/food/orders/{order_id}/status", json={"status": "PREPARING"}, headers=admin_headers)
    res_ready = client.post(f"/api/v1/food/orders/{order_id}/status", json={"status": "READY"}, headers=admin_headers)
    assert res_ready.status_code == 200
    assert res_ready.json()["status"] == "READY"

    # 4. Attempt invalid pickup code -> REJECTED
    res_wrong_code = client.post(
        f"/api/v1/food/orders/{order_id}/verify-pickup",
        json={"pickup_code": "000000"},
        headers=admin_headers,
    )
    assert res_wrong_code.status_code == 400
    assert "Invalid pickup code" in res_wrong_code.json()["detail"]

    # 5. Successful pickup verification with correct code
    res_verify = client.post(
        f"/api/v1/food/orders/{order_id}/verify-pickup",
        json={"pickup_code": pickup_code},
        headers=admin_headers,
    )
    assert res_verify.status_code == 200
    verify_resp = res_verify.json()
    assert verify_resp["success"] is True
    assert verify_resp["status"] == "COMPLETED"

    # 6. Check order state in DB
    db_order = db.query(FoodOrder).filter(FoodOrder.order_id == uuid.UUID(order_id)).first()
    assert db_order.status == "COMPLETED"
    assert db_order.payment_status == "PAID_ON_PICKUP"
    assert db_order.pickup_verified_at is not None

    # 7. Student submits review for completed order
    res_review = client.post(
        f"/api/v1/food/orders/{order_id}/reviews",
        json={"rating": 5, "comment": "Crispy and fresh, perfect turnaround!"},
        headers=student_headers,
    )
    assert res_review.status_code == 201
    assert res_review.json()["rating"] == 5

    # 8. Duplicate review attempt on same order -> REJECTED
    res_dup_review = client.post(
        f"/api/v1/food/orders/{order_id}/reviews",
        json={"rating": 4, "comment": "Trying to review again"},
        headers=student_headers,
    )
    assert res_dup_review.status_code == 400
    assert "already submitted a review" in res_dup_review.json()["detail"]


def test_cross_user_isolation(client: TestClient, student_token: str, student_maya_token: str, db: Session):
    alex_headers = {"Authorization": f"Bearer {student_token}"}
    maya_headers = {"Authorization": f"Bearer {student_maya_token}"}

    # Alex creates an order
    item = db.query(MenuItem).first()
    client.delete("/api/v1/food/cart/", headers=alex_headers)
    client.post(
        "/api/v1/food/cart/items",
        json={"item_id": str(item.item_id), "quantity": 1},
        headers=alex_headers,
    )
    order = client.post("/api/v1/food/orders/checkout", json={}, headers=alex_headers).json()
    order_id = order["order_id"]

    # Maya attempts to view Alex's order -> 403 Forbidden
    res_maya_access = client.get(f"/api/v1/food/orders/{order_id}", headers=maya_headers)
    assert res_maya_access.status_code == 403
    assert "Access denied" in res_maya_access.json()["detail"]


def test_cross_vendor_isolation(client: TestClient, vendor_token: str, db: Session):
    # Chef Rajesh owns Canteen/Bakery, NOT outside campus stalls like Thatte Idli
    vendor_headers = {"Authorization": f"Bearer {vendor_token}"}
    unowned_id = "b1111111-1111-4111-c111-111111111111"

    # Vendor attempts to create a category on a restaurant they do not own -> 403 Forbidden
    res_unauth = client.post(
        f"/api/v1/food/vendor/restaurants/{unowned_id}/categories",
        json={"name": "Hacked Category"},
        headers=vendor_headers,
    )
    assert res_unauth.status_code == 403
    assert "You do not manage this restaurant" in res_unauth.json()["detail"]
