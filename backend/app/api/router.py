from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import accounts, admin, analytics, churn, customers, health, orders, products, recommendations
from app.core.config import settings

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(products.router, prefix=settings.api_v1_prefix, tags=["products"])
api_router.include_router(orders.router, prefix=settings.api_v1_prefix, tags=["storefront"])
api_router.include_router(recommendations.router, prefix=settings.api_v1_prefix, tags=["recommendations"])
api_router.include_router(accounts.router, prefix=settings.api_v1_prefix, tags=["accounts"])
api_router.include_router(churn.router, prefix=settings.api_v1_prefix, tags=["churn"])
api_router.include_router(customers.router, prefix=settings.api_v1_prefix, tags=["customers"])
api_router.include_router(analytics.router, prefix=settings.api_v1_prefix, tags=["analytics"])
api_router.include_router(admin.router, prefix=settings.api_v1_prefix, tags=["admin"])
