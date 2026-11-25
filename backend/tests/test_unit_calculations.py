import uuid
from decimal import Decimal
from datetime import datetime
from app.core.security import generate_pickup_code, hash_pickup_code, verify_pickup_code
from app.services.order_service import ALLOWED_TRANSITIONS
from app.services.cart_service import CAMPUS_TAX_RATE, CAMPUS_PACKAGING_FEE, CartService
from app.models.cart import Cart, CartItem
from app.models.menu import MenuItem
from app.services.recommendation_service import RecommendationService
from app.schemas.recommendation import RecommendationRequest


def test_pickup_code_generation_and_hmac():
    code = generate_pickup_code()
    assert len(code) == 6
    assert code.isdigit()

    order_id = str(uuid.uuid4())
    stored_hash = hash_pickup_code(code, order_id)
    assert len(stored_hash) == 64  # SHA256 hex length

    # Valid verification
    assert verify_pickup_code(code, order_id, stored_hash) is True

    # Tampered code
    wrong_code = "000000" if code != "000000" else "111111"
    assert verify_pickup_code(wrong_code, order_id, stored_hash) is False

    # Tampered order_id
    another_order = str(uuid.uuid4())
    assert verify_pickup_code(code, another_order, stored_hash) is False


def test_order_state_transitions_matrix():
    # Valid forward transitions
    assert "ACCEPTED" in ALLOWED_TRANSITIONS["PLACED"]
    assert "CANCELLED" in ALLOWED_TRANSITIONS["PLACED"]
    assert "REJECTED" in ALLOWED_TRANSITIONS["PLACED"]
    assert "PREPARING" in ALLOWED_TRANSITIONS["ACCEPTED"]
    assert "READY" in ALLOWED_TRANSITIONS["PREPARING"]
    assert "COMPLETED" in ALLOWED_TRANSITIONS["READY"]

    # Terminal states cannot transition further
    assert ALLOWED_TRANSITIONS["COMPLETED"] == []
    assert ALLOWED_TRANSITIONS["CANCELLED"] == []
    assert ALLOWED_TRANSITIONS["REJECTED"] == []

    # Invalid backward transitions
    assert "PLACED" not in ALLOWED_TRANSITIONS["ACCEPTED"]
    assert "PREPARING" not in ALLOWED_TRANSITIONS["READY"]


def test_cart_monetary_calculations():
    cart = Cart(
        cart_id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        restaurant_id=uuid.uuid4(),
        updated_at=datetime.utcnow(),
    )
    item1 = MenuItem(
        item_id=uuid.uuid4(),
        restaurant_id=cart.restaurant_id,
        category_id=uuid.uuid4(),
        name="Thali",
        price=Decimal("120.00"),
        dietary_type="VEG",
        is_available=True,
        preparation_time_minutes=10,
        spice_level="MEDIUM",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    ci1 = CartItem(
        cart_item_id=uuid.uuid4(),
        cart_id=cart.cart_id,
        item_id=item1.item_id,
        quantity=2,
        item=item1,
    )
    cart.items = [ci1]

    resp = CartService.build_cart_response(cart)
    # Subtotal = 120.00 * 2 = 240.00
    assert resp.subtotal_amount == Decimal("240.00")
    # Tax = 5% of 240.00 = 12.00
    assert resp.tax_amount == Decimal("12.00")
    # Packaging fee = 5.00
    assert resp.fee_amount == Decimal("5.00")
    # Total = 240.00 + 12.00 + 5.00 = 257.00
    assert resp.total_amount == Decimal("257.00")
    assert resp.total_items_count == 2
