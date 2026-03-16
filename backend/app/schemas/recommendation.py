from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field


class RecommendationRequestBase(BaseModel):
    country: str | None = None
    customer_id: str | None = None
    min_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    min_lift: float = Field(default=0.0, ge=0.0)
    limit: int = Field(default=8, ge=1, le=24)


class ProductRecommendationRequest(RecommendationRequestBase):
    stock_code: str


class CartRecommendationRequest(RecommendationRequestBase):
    stock_codes: list[str] = Field(min_length=1)


class RecommendationItemRead(BaseModel):
    stock_code: str
    name: str
    description: str
    image_url: str | None
    unit_price: Decimal | None
    source: str
    score: float
    reason: str
    confidence: float | None = None
    lift: float | None = None


class RecommendationSectionRead(BaseModel):
    title: str
    items: list[RecommendationItemRead]


class RecommendationResponse(BaseModel):
    context: dict[str, str | int | None]
    sections: list[RecommendationSectionRead]
