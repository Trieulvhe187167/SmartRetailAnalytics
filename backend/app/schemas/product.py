from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    stock_code: str
    name: str
    description: str
    unit_price: Decimal
    image_url: str | None
    rating: float
    review_count: int
    is_best_seller: bool
    countries_available: list[str]
    source: str


class ProductListResponse(BaseModel):
    items: list[ProductRead]
    total: int
