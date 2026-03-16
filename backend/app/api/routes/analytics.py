from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.schemas.analytics import (
    BasketRuleExplorerResponse,
    CountryInsightsResponse,
    CountryOptionRead,
    DashboardResponse,
    SegmentDetailRead,
    SegmentOverviewRead,
)
from app.services.analytics import (
    explore_basket_rules,
    get_country_insights,
    get_country_options,
    get_dashboard,
    get_segment_detail,
    get_segments_summary,
)

router = APIRouter()


@router.get("/analytics/data-sources")
def get_data_sources() -> dict[str, dict[str, str | bool]]:
    def _file_status(path) -> dict[str, str | bool]:
        return {"path": str(path), "exists": path.exists()}

    return {
        "clean_transactions": _file_status(settings.clean_transactions_path),
        "customer_model_data": _file_status(settings.customer_model_data_path),
        "rules_global": _file_status(settings.rules_global_path),
        "rules_by_country_dir": _file_status(settings.rules_by_country_dir),
        "cluster_summary": _file_status(settings.cluster_summary_path),
        "cluster_profile": _file_status(settings.cluster_profile_path),
        "customers_with_cluster": _file_status(settings.customers_with_cluster_path),
        "top_products_by_cluster": _file_status(settings.top_products_by_cluster_path),
        "top_products_by_country_cluster": _file_status(settings.top_products_by_country_cluster_path),
        "best_model": _file_status(settings.best_model_path),
        "model_metrics": _file_status(settings.model_metrics_path),
        "business_insights": _file_status(settings.business_insights_path),
    }


@router.get("/analytics/countries", response_model=list[CountryOptionRead])
def list_countries() -> list[CountryOptionRead]:
    return [CountryOptionRead(**item) for item in get_country_options()]


@router.get("/analytics/dashboard", response_model=DashboardResponse)
def analytics_dashboard(
    country: str | None = Query(default=None),
    date_from: str | None = Query(default=None),
    date_to: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> DashboardResponse:
    return DashboardResponse(**get_dashboard(db, country=country, date_from=date_from, date_to=date_to))


@router.get("/analytics/country-insights", response_model=CountryInsightsResponse)
def country_insights(country: str = Query(...), db: Session = Depends(get_db)) -> CountryInsightsResponse:
    result = get_country_insights(db, country=country)
    if not result["top_products"] and not result["segment_distribution"]:
        raise HTTPException(status_code=404, detail="Country insights not found.")
    return CountryInsightsResponse(**result)


@router.get("/analytics/segments", response_model=list[SegmentOverviewRead])
def segment_summaries(db: Session = Depends(get_db)) -> list[SegmentOverviewRead]:
    return [SegmentOverviewRead(**item) for item in get_segments_summary(db)]


@router.get("/analytics/segments/{cluster_id}", response_model=SegmentDetailRead)
def segment_detail(cluster_id: int, db: Session = Depends(get_db)) -> SegmentDetailRead:
    result = get_segment_detail(db, cluster_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Segment not found.")
    return SegmentDetailRead(**result)


@router.get("/analytics/basket-rules", response_model=BasketRuleExplorerResponse)
def basket_rules(
    stock_code: str = Query(...),
    country: str | None = Query(default=None),
    min_confidence: float = Query(default=0.0, ge=0.0, le=1.0),
    min_lift: float = Query(default=0.0, ge=0.0),
    limit: int = Query(default=10, ge=1, le=50),
) -> BasketRuleExplorerResponse:
    return BasketRuleExplorerResponse(**explore_basket_rules(stock_code, country, min_confidence, min_lift, limit))
