from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.recommendation import CartRecommendationRequest, ProductRecommendationRequest, RecommendationResponse
from app.services.recommendations import get_cart_recommendations, get_product_recommendations

router = APIRouter()


@router.post("/recommendations/product", response_model=RecommendationResponse)
def product_recommendations(payload: ProductRecommendationRequest, db: Session = Depends(get_db)) -> RecommendationResponse:
    result = get_product_recommendations(
        db,
        stock_code=payload.stock_code,
        country=payload.country,
        customer_id=payload.customer_id,
        min_confidence=payload.min_confidence,
        min_lift=payload.min_lift,
        limit=payload.limit,
    )
    return RecommendationResponse(**result)


@router.post("/recommendations/cart", response_model=RecommendationResponse)
def cart_recommendations(payload: CartRecommendationRequest, db: Session = Depends(get_db)) -> RecommendationResponse:
    result = get_cart_recommendations(
        db,
        stock_codes=payload.stock_codes,
        country=payload.country,
        customer_id=payload.customer_id,
        min_confidence=payload.min_confidence,
        min_lift=payload.min_lift,
        limit=payload.limit,
    )
    return RecommendationResponse(**result)
