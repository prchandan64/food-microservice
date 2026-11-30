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


def test_pickup_pin_failed_attempt_lockout(
    client: TestClient,
    student_token: str,
    vendor_token: str,
    admin_token: str,
    db: Session,
):
    """Verify persistent bounded attempt rate limiting on 6-digit pickup PINs.
    Unauthorized roles (STUDENT) are rejected immediately (403).
    Authorized vendor gets 5 attempts before order is persistently locked (429).
    Authorized admin can securely unlock the order and reset failed attempts.
    """
    student_headers = {"Authorization": f"Bearer {student_token}"}
    vendor_headers = {"Authorization": f"Bearer {vendor_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 1. Place order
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
    correct_pin = order_data["pickup_code"]

    # Advance order to READY
    client.post(f"/api/v1/food/orders/{order_id}/status", json={"status": "ACCEPTED"}, headers=vendor_headers)
    client.post(f"/api/v1/food/orders/{order_id}/status", json={"status": "PREPARING"}, headers=vendor_headers)
    client.post(f"/api/v1/food/orders/{order_id}/status", json={"status": "READY"}, headers=vendor_headers)

    # 2. Unauthorized user (Student) attempts to call verify-pickup -> 403 Forbidden
    res_student_verify = client.post(
        f"/api/v1/food/orders/{order_id}/verify-pickup",
        json={"pickup_code": correct_pin},
        headers=student_headers,
    )
    assert res_student_verify.status_code == 403
    assert "Requires one of ['VENDOR', 'ADMIN'] role" in res_student_verify.json()["detail"]

    # 3. Authorized vendor enters wrong PIN repeatedly (5 attempts)
    for attempt in range(1, 6):
        res_fail = client.post(
            f"/api/v1/food/orders/{order_id}/verify-pickup",
            json={"pickup_code": f"99999{attempt}"},
            headers=vendor_headers,
        )
        assert res_fail.status_code == 400
        expected_remaining = 5 - attempt
        assert f"{expected_remaining} attempts remaining" in res_fail.json()["detail"]

    # 4. Check that order's failed_pickup_attempts is persistently 5 in database
    db_order = db.query(FoodOrder).filter(FoodOrder.order_id == uuid.UUID(order_id)).first()
    assert db_order.failed_pickup_attempts == 5

    # 5. 6th attempt with CORRECT PIN must now be locked out with 429 Too Many Requests
    res_locked = client.post(
        f"/api/v1/food/orders/{order_id}/verify-pickup",
        json={"pickup_code": correct_pin},
        headers=vendor_headers,
    )
    assert res_locked.status_code == 429
    assert "Maximum pickup verification attempts exceeded" in res_locked.json()["detail"]

    # 6. Student or vendor cannot unlock -> 403 Forbidden
    res_student_unlock = client.post(f"/api/v1/food/admin/orders/{order_id}/unlock", headers=student_headers)
    assert res_student_unlock.status_code == 403

    # 7. Authorized Admin unlocks the locked order
    res_admin_unlock = client.post(f"/api/v1/food/admin/orders/{order_id}/unlock", headers=admin_headers)
    assert res_admin_unlock.status_code == 200
    assert res_admin_unlock.json()["failed_pickup_attempts"] == 0

    # 8. Now authorized vendor can successfully verify with the correct PIN
    res_success_after_unlock = client.post(
        f"/api/v1/food/orders/{order_id}/verify-pickup",
        json={"pickup_code": correct_pin},
        headers=vendor_headers,
    )
    assert res_success_after_unlock.status_code == 200
    assert res_success_after_unlock.json()["success"] is True
    assert res_success_after_unlock.json()["status"] == "COMPLETED"


def test_production_security_guards_and_demo_auth(monkeypatch):
    """Verify settings validation rejects insecure secrets in production
    and demo endpoints respect ENABLE_DEMO_LOGIN toggle.
    """
    import pytest
    from app.core.config import Settings

    # Isolate from container host environment variables
    monkeypatch.delenv("TRANSPORTATION_TIMEOUT_SECONDS", raising=False)
    monkeypatch.delenv("ENVIRONMENT", raising=False)
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delenv("ENABLE_DEMO_LOGIN", raising=False)

    # 1. Reject default insecure secret when ENVIRONMENT is production
    with pytest.raises(ValueError) as excinfo:
        Settings(ENVIRONMENT="production")
    assert "Insecure or default SECRET_KEY detected" in str(excinfo.value)

    # 2. Strong secret in production succeeds and defaults ENABLE_DEMO_LOGIN to False
    prod_settings = Settings(ENVIRONMENT="production", SECRET_KEY="a" * 32)
    assert prod_settings.ENVIRONMENT == "production"
    assert prod_settings.ENABLE_DEMO_LOGIN is False
    assert prod_settings.TRANSPORTATION_TIMEOUT_SECONDS == 1.5

    # 3. Explicit ENABLE_DEMO_LOGIN=True in production is allowed (e.g. cloud evaluation staging)
    staging_settings = Settings(ENVIRONMENT="production", SECRET_KEY="b" * 32, ENABLE_DEMO_LOGIN=True)
    assert staging_settings.ENABLE_DEMO_LOGIN is True


def test_demo_login_disabled_behavior(client: TestClient, monkeypatch):
    """Verify endpoints correctly enforce ENABLE_DEMO_LOGIN=False."""
    from app.core.config import settings

    # In default dev mode, demo login works
    res_dev = client.post("/api/v1/food/auth/demo-login", json={"persona": "student_alex"})
    assert res_dev.status_code == 200
    assert "access_token" in res_dev.json()

    # When demo login is disabled:
    monkeypatch.setattr(settings, "ENABLE_DEMO_LOGIN", False)

    # 1. /auth/demo-login returns 403 Forbidden
    res_disabled = client.post("/api/v1/food/auth/demo-login", json={"persona": "student_alex"})
    assert res_disabled.status_code == 403
    assert "Demo login is disabled in production environments" in res_disabled.json()["detail"]

    # 2. /auth/personas returns 403 Forbidden
    res_personas = client.get("/api/v1/food/auth/personas")
    assert res_personas.status_code == 403
    assert "Demonstration personas list is disabled" in res_personas.json()["detail"]

    # 3. dev_ mock token in headers returns 401 Unauthorized
    res_mock_token = client.get("/api/v1/food/auth/me", headers={"Authorization": "Bearer dev_student_alex"})
    assert res_mock_token.status_code == 401
    assert "Development mock tokens are disabled in production mode" in res_mock_token.json()["detail"]

    # 4. /auth/login rejects arbitrary demo login
    res_login_disabled = client.post(
        "/api/v1/food/auth/login",
        json={"username_or_email": "student_alex", "password": "any"},
    )
    assert res_login_disabled.status_code == 403
    assert "Demonstration persona sign-in is disabled" in res_login_disabled.json()["detail"]

