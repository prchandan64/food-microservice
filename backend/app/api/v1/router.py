from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    restaurants,
    cart,
    orders,
    vendor,
    admin,
    recommendations,
    integration,
)

api_v1_router = APIRouter()

api_v1_router.include_router(auth.router, prefix="/auth", tags=["Food Authentication & Personas"])
api_v1_router.include_router(restaurants.router, prefix="/restaurants", tags=["Restaurants & Menus"])
api_v1_router.include_router(cart.router, prefix="/cart", tags=["Shopping Cart"])
api_v1_router.include_router(orders.router, prefix="/orders", tags=["Orders & Pickup Verification"])
api_v1_router.include_router(vendor.router, prefix="/vendor", tags=["Vendor Operations"])
api_v1_router.include_router(admin.router, prefix="/admin", tags=["Food Administration"])
api_v1_router.include_router(recommendations.router, prefix="/recommendations", tags=["Explainable Recommendations"])
api_v1_router.include_router(integration.router, prefix="/integration", tags=["Transit Integration & Stop Pickup"])
