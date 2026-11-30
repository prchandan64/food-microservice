import uuid
from decimal import Decimal
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.security import generate_pickup_code, hash_pickup_code, verify_pickup_code
from app.services.order_service import ALLOWED_TRANSITIONS
from app.services.cart_service import CAMPUS_TAX_RATE, CAMPUS_PACKAGING_FEE, CartService
from app.models.cart import Cart, CartItem
from app.models.menu import MenuItem
from app.models.restaurant import Restaurant
from app.models.order import FoodOrder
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


def test_recommendation_scoring_engine(db: Session):
    # 1. Dietary Filtering & Elimination
    req_veg = RecommendationRequest(dietary_preference="VEG", max_budget=150)
    res_veg = RecommendationService.get_recommendations(db, None, req_veg)
    assert res_veg.total_recommendations > 0
    assert res_veg.algorithm == "Explainable Multi-Criteria Academic Scoring Engine (MCA-SE)"
    for r in res_veg.recommendations:
        assert any("verified VEG option" in reason for reason in r.reasons)
        assert all(it.dietary_type == "VEG" for it in r.suggested_items)

    # 2. Budget Scoring & Penalties
    req_low_budget = RecommendationRequest(dietary_preference="VEG", max_budget=30)
    res_low = RecommendationService.get_recommendations(db, None, req_low_budget)
    assert res_low.total_recommendations > 0
    has_bonus = any(any("under your ₹30 budget" in reason for reason in r.reasons) for r in res_low.recommendations)
    assert has_bonus

    # 3. Cuisine Preferences (bonus +15, penalty -5)
    req_cuisine = RecommendationRequest(cuisine_preference="South Indian", dietary_preference="ANY")
    res_cuisine = RecommendationService.get_recommendations(db, None, req_cuisine)
    top_r = res_cuisine.recommendations[0]
    assert "South Indian" in top_r.restaurant.cuisine_type
    assert any("Specializes in your preferred cuisine" in reason for reason in top_r.reasons)

    # 4. Preparation Time Scoring
    req_fast = RecommendationRequest(max_prep_time_minutes=10)
    res_fast = RecommendationService.get_recommendations(db, None, req_fast)
    for r in res_fast.recommendations[:3]:
        assert r.restaurant.estimated_prep_time_minutes <= 15
        assert any("Express turnaround" in reason or "Fast preparation time" in reason for reason in r.reasons)

    # 5. Rating & User Affinity Scoring
    user_id = uuid.uuid4()
    res_no_affinity = RecommendationService.get_recommendations(db, user_id, RecommendationRequest())
    assert all(not any("previous orders" in reason for reason in r.reasons) for r in res_no_affinity.recommendations)

    target_rest = db.query(Restaurant).first()
    mock_order = FoodOrder(
        order_id=str(uuid.uuid4()),
        order_number="TEST-AFFINITY-1",
        user_id=str(user_id),
        restaurant_id=target_rest.restaurant_id,
        status="COMPLETED",
        subtotal_amount=Decimal("100.00"),
        total_amount=Decimal("105.00"),
        pickup_code="123456",
        pickup_verification_hash="hash123",
        created_at=datetime.utcnow(),
    )
    db.add(mock_order)
    db.flush()

    res_with_affinity = RecommendationService.get_recommendations(db, user_id, RecommendationRequest())
    affinity_rec = next((r for r in res_with_affinity.recommendations if r.restaurant.restaurant_id == target_rest.restaurant_id), None)
    assert affinity_rec is not None
    assert any("Based on your previous orders" in reason for reason in affinity_rec.reasons)

    # 6. Score boundaries & descending rank
    scores = [r.overall_score for r in res_with_affinity.recommendations]
    assert all(0.0 <= s <= 100.0 for s in scores)
    assert scores == sorted(scores, reverse=True)

    # 7. Unavailable Menu Items Excluded
    item_to_disable = db.query(MenuItem).filter(MenuItem.restaurant_id == target_rest.restaurant_id).first()
    item_to_disable.is_available = False
    db.flush()
    res_avail = RecommendationService.get_recommendations(db, None, RecommendationRequest())
    for r in res_avail.recommendations:
        if r.restaurant.restaurant_id == target_rest.restaurant_id:
            assert all(it.item_id != item_to_disable.item_id for it in r.suggested_items)

