from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.order import OrderRead


class SeedCatalogRequest(BaseModel):
    reset: bool = False


class SeedCatalogResponse(BaseModel):
    inserted: int
    updated: int
    total_products: int


class BootstrapRequest(BaseModel):
    reset_catalog: bool = False
    reset_registry: bool = False


class BootstrapResponse(BaseModel):
    run_id: int
    status: str
    catalog_inserted: int
    catalog_updated: int
    total_products: int
    models_created: int
    models_updated: int
    log_lines: list[str]


class PipelineRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    run_type: str
    status: str
    source_file: str | None
    started_at: datetime | None
    finished_at: datetime | None
    log_text: str | None


class ModelRegistryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    model_name: str
    version: str
    artifact_path: str
    metrics_path: str | None
    trained_at: datetime | None
    notes: str | None


class AdminProductBase(BaseModel):
    name: str
    description: str
    unit_price: Decimal = Field(gt=0)
    image_url: str | None = None
    rating: float = Field(default=4.0, ge=0.0, le=5.0)
    review_count: int = Field(default=0, ge=0)
    is_best_seller: bool = False
    countries_available: list[str] = Field(default_factory=list)
    source: str = "admin_manual"


class AdminProductCreate(AdminProductBase):
    stock_code: str


class AdminProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    unit_price: Decimal | None = Field(default=None, gt=0)
    image_url: str | None = None
    rating: float | None = Field(default=None, ge=0.0, le=5.0)
    review_count: int | None = Field(default=None, ge=0)
    is_best_seller: bool | None = None
    countries_available: list[str] | None = None
    source: str | None = None


class AdminProductRead(BaseModel):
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
    created_at: datetime | None
    updated_at: datetime | None


class AdminProductListResponse(BaseModel):
    items: list[AdminProductRead]
    total: int


class OrderStatusUpdateRequest(BaseModel):
    status: str


class AdminOrderSummaryBucket(BaseModel):
    label: str
    count: int
    revenue: Decimal


class AdminOrderSummaryRead(BaseModel):
    total_orders: int
    total_revenue: Decimal
    status_breakdown: list[AdminOrderSummaryBucket]
    country_breakdown: list[AdminOrderSummaryBucket]
    segment_breakdown: list[AdminOrderSummaryBucket]


class AdminOrderListResponse(BaseModel):
    items: list[OrderRead]
    total: int


class DemoSeedRequest(BaseModel):
    reset_existing: bool = True


class DemoSeedAccountRead(BaseModel):
    email: str
    customer_id: str | None
    country: str
    segment: str | None
    churn_label: str | None


class DemoSeedResponse(BaseModel):
    accounts: list[DemoSeedAccountRead]
    order_numbers: list[str]
    notes: list[str]


class DemoRunbookStep(BaseModel):
    step: int
    title: str
    endpoint: str
    method: str
    purpose: str


class DemoRunbookResponse(BaseModel):
    checklist: list[str]
    steps: list[DemoRunbookStep]
