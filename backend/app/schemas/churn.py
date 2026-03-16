from __future__ import annotations

from pydantic import BaseModel, Field


class ChurnFeatureInput(BaseModel):
    country: str
    recency: float = Field(ge=0)
    frequency: float = Field(ge=0)
    monetary: float = Field(ge=0)
    avg_order_value: float = Field(ge=0)
    avg_basket_size: float = Field(ge=0)


class ChurnPredictionRequest(BaseModel):
    customer_id: str | None = None
    features: ChurnFeatureInput | None = None


class ChurnFactorRead(BaseModel):
    feature: str
    impact: str
    magnitude: float
    detail: str


class ChurnPredictionResponse(BaseModel):
    customer_id: str | None
    probability: float
    label: str
    source: str
    top_factors: list[ChurnFactorRead]
    recommended_action: str
    warnings: list[str]
    feature_snapshot: ChurnFeatureInput
