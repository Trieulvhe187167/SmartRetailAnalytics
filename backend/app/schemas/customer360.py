from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.schemas.churn import ChurnPredictionResponse
from app.schemas.recommendation import RecommendationSectionRead


class Customer360RfmRead(BaseModel):
    recency: float
    frequency: float
    monetary: float
    avg_order_value: float
    avg_basket_size: float


class Customer360SegmentRead(BaseModel):
    cluster_id: int | None
    cluster_name: str | None


class CustomerPurchaseRead(BaseModel):
    invoice_no: str
    invoice_date: datetime
    order_total: float
    item_count: int
    stock_codes: list[str]


class Customer360Response(BaseModel):
    customer_id: str
    country: str
    rfm: Customer360RfmRead
    segment: Customer360SegmentRead
    churn_prediction: ChurnPredictionResponse
    recent_purchases: list[CustomerPurchaseRead]
    recommendations: list[RecommendationSectionRead]
