import uuid
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.menu import MenuItem
from app.models.order import FoodOrder


def test_idempotent_checkout_prevents_duplicate_orders(client: TestClient, student_token: str, db: Session):
    headers = {"Authorization": f"Bearer {student_token}"}
    item = db.query(MenuItem).filter(MenuItem.is_available == True).first()

    idemp_key = f"unique-key-{uuid.uuid4()}"

    # Setup cart
    client.delete("/api/v1/food/cart/", headers=headers)
    client.post(
        "/api/v1/food/cart/items",
        json={"item_id": str(item.item_id), "quantity": 1},
        headers=headers,
    )

    # First checkout
    res1 = client.post(
        "/api/v1/food/orders/checkout",
        json={"idempotency_key": idemp_key},
        headers=headers,
    )
    assert res1.status_code == 201
    order1 = res1.json()

    # Second checkout with identical idempotency_key (simulating network retry)
    res2 = client.post(
        "/api/v1/food/orders/checkout",
        json={"idempotency_key": idemp_key},
        headers=headers,
    )
    assert res2.status_code == 201
    order2 = res2.json()

    # Must return identical order, NOT create a second duplicate order
    assert order1["order_id"] == order2["order_id"]
    assert order1["order_number"] == order2["order_number"]


def test_inventory_decrement_and_restoration_on_cancel(client: TestClient, student_token: str, admin_token: str, db: Session):
    headers = {"Authorization": f"Bearer {student_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Find item with tracked stock
    item = db.query(MenuItem).filter(MenuItem.inventory_count != None).first()
    assert item is not None
    initial_stock = item.inventory_count

    # Order 3 units
    client.delete("/api/v1/food/cart/", headers=headers)
    client.post(
        "/api/v1/food/cart/items",
        json={"item_id": str(item.item_id), "quantity": 3},
        headers=headers,
    )
    res_order = client.post(
        "/api/v1/food/orders/checkout",
        json={},
        headers=headers,
    )
    assert res_order.status_code == 201
    order_data = res_order.json()

    # Verify inventory was decremented
    db.refresh(item)
    assert item.inventory_count == initial_stock - 3

    # Cancel order -> inventory must be restored!
    res_cancel = client.post(
        f"/api/v1/food/orders/{order_data['order_id']}/cancel",
        headers=headers,
    )
    assert res_cancel.status_code == 200

    db.refresh(item)
    assert item.inventory_count == initial_stock
