from __future__ import annotations

from pydantic import BaseModel


class CountryOptionRead(BaseModel):
    country: str
    transaction_count: int


class CountryPresenceRead(BaseModel):
    country: str
    customer_count: int


class CountryMetricRead(BaseModel):
    country: str
    revenue: float
    orders: int
    customers: int


class ProductInsightRead(BaseModel):
    stock_code: str
    description: str
    revenue: float
    quantity: int
    order_lines: int
    image_url: str | None = None


class SegmentDistributionRead(BaseModel):
    cluster_id: int
    cluster_name: str
    count: int
    percentage: float


class DashboardKpisRead(BaseModel):
    total_revenue: float
    total_orders: int
    total_customers: int
    top_countries: list[str]


class DashboardResponse(BaseModel):
    filters: dict[str, str | None]
    kpis: DashboardKpisRead
    revenue_by_country: list[CountryMetricRead]
    top_products: list[ProductInsightRead]
    segment_distribution: list[SegmentDistributionRead]


class RuleInsightRead(BaseModel):
    antecedents: list[str]
    consequents: list[str]
    support: float
    confidence: float
    lift: float
    reason: str
    source: str


class CountryInsightsResponse(BaseModel):
    country: str
    top_products: list[ProductInsightRead]
    top_bundles: list[RuleInsightRead]
    segment_distribution: list[SegmentDistributionRead]
    marketing_recommendation: str
    rules_source: str


class SegmentOverviewRead(BaseModel):
    cluster_id: int
    cluster_name: str
    customer_count: int
    customer_pct: float
    mean_recency: float
    mean_frequency: float
    mean_monetary: float
    mean_avg_order_value: float
    mean_avg_basket_size: float
    suggested_action: str | None = None
    top_products: list[ProductInsightRead]


class SegmentDetailRead(BaseModel):
    cluster_id: int
    cluster_name: str
    customer_count: int
    customer_pct: float
    mean_recency: float
    mean_frequency: float
    mean_monetary: float
    mean_avg_order_value: float
    mean_avg_basket_size: float
    suggested_action: str | None = None
    top_products: list[ProductInsightRead]
    country_presence: list[CountryPresenceRead]


class BasketRuleExplorerItemRead(BaseModel):
    antecedents: list[str]
    consequents: list[str]
    consequent_descriptions: list[str]
    support: float
    confidence: float
    lift: float
    reason: str
    source: str


class BasketRuleExplorerResponse(BaseModel):
    stock_code: str
    country: str | None
    source: str
    items: list[BasketRuleExplorerItemRead]
