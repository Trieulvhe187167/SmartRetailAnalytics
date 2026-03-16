from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.models.model_registry import ModelRegistry
from app.models.pipeline_run import PipelineRun
from app.schemas.admin import (
    AdminOrderListResponse,
    AdminOrderSummaryRead,
    AdminProductCreate,
    AdminProductListResponse,
    AdminProductRead,
    AdminProductUpdate,
    BootstrapRequest,
    BootstrapResponse,
    DemoRunbookResponse,
    DemoSeedRequest,
    DemoSeedResponse,
    ModelRegistryRead,
    OrderStatusUpdateRequest,
    PipelineRunRead,
    SeedCatalogRequest,
    SeedCatalogResponse,
)
from app.schemas.order import OrderRead
from app.services.admin_bootstrap import bootstrap_application, register_model_artifacts
from app.services.admin_demo import build_demo_runbook, seed_demo_scenarios
from app.services.admin_management import (
    build_order_summary,
    create_admin_product,
    delete_admin_product,
    list_admin_orders,
    list_admin_products,
    update_admin_product,
    update_order_status,
)
from app.services.catalog_seed import seed_products

router = APIRouter()


@router.get("/admin/pipeline-runs", response_model=list[PipelineRunRead])
def list_pipeline_runs(db: Session = Depends(get_db)) -> list[PipelineRunRead]:
    runs = db.execute(select(PipelineRun).order_by(PipelineRun.created_at.desc())).scalars().all()
    return [PipelineRunRead.model_validate(run) for run in runs]


@router.get("/admin/model-registry", response_model=list[ModelRegistryRead])
def list_model_registry(db: Session = Depends(get_db)) -> list[ModelRegistryRead]:
    records = db.execute(select(ModelRegistry).order_by(ModelRegistry.created_at.desc())).scalars().all()
    return [ModelRegistryRead.model_validate(record) for record in records]


@router.post("/admin/catalog/seed", response_model=SeedCatalogResponse)
def run_catalog_seed(payload: SeedCatalogRequest, db: Session = Depends(get_db)) -> SeedCatalogResponse:
    result = seed_products(db=db, csv_path=settings.clean_transactions_path, reset=payload.reset)
    return SeedCatalogResponse(**result)


@router.post("/admin/model-registry/bootstrap")
def bootstrap_model_registry(reset: bool = False, db: Session = Depends(get_db)) -> dict[str, int]:
    return register_model_artifacts(db=db, settings=settings, reset=reset)


@router.post("/admin/bootstrap", response_model=BootstrapResponse)
def run_app_bootstrap(payload: BootstrapRequest, db: Session = Depends(get_db)) -> BootstrapResponse:
    result = bootstrap_application(
        db=db,
        settings=settings,
        reset_catalog=payload.reset_catalog,
        reset_registry=payload.reset_registry,
    )
    return BootstrapResponse(**result)


@router.post("/admin/demo/seed", response_model=DemoSeedResponse)
def admin_seed_demo(payload: DemoSeedRequest, db: Session = Depends(get_db)) -> DemoSeedResponse:
    try:
        result = seed_demo_scenarios(db, reset_existing=payload.reset_existing)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return DemoSeedResponse(**result)


@router.get("/admin/demo/runbook", response_model=DemoRunbookResponse)
def admin_demo_runbook() -> DemoRunbookResponse:
    return DemoRunbookResponse(**build_demo_runbook())


@router.get("/admin/products", response_model=AdminProductListResponse)
def admin_list_products(
    search: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> AdminProductListResponse:
    items, total = list_admin_products(db, search=search, limit=limit, offset=offset)
    return AdminProductListResponse(items=[AdminProductRead.model_validate(item) for item in items], total=total)


@router.post("/admin/products", response_model=AdminProductRead, status_code=status.HTTP_201_CREATED)
def admin_create_product(payload: AdminProductCreate, db: Session = Depends(get_db)) -> AdminProductRead:
    try:
        product = create_admin_product(db, payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return AdminProductRead.model_validate(product)


@router.patch("/admin/products/{stock_code}", response_model=AdminProductRead)
def admin_update_product(stock_code: str, payload: AdminProductUpdate, db: Session = Depends(get_db)) -> AdminProductRead:
    updates = payload.model_dump(exclude_unset=True)
    product = update_admin_product(db, stock_code, updates)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    return AdminProductRead.model_validate(product)


@router.delete("/admin/products/{stock_code}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_product(stock_code: str, db: Session = Depends(get_db)) -> Response:
    deleted = delete_admin_product(db, stock_code)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/admin/orders", response_model=AdminOrderListResponse)
def admin_orders(
    status_filter: str | None = Query(default=None, alias="status"),
    country: str | None = Query(default=None),
    segment: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> AdminOrderListResponse:
    items, total = list_admin_orders(
        db,
        repo_root=settings.repo_root,
        status=status_filter,
        country=country,
        segment=segment,
        limit=limit,
        offset=offset,
    )
    return AdminOrderListResponse(items=[OrderRead(**item) for item in items], total=total)


@router.patch("/admin/orders/{order_number}/status", response_model=OrderRead)
def admin_update_order_status(order_number: str, payload: OrderStatusUpdateRequest, db: Session = Depends(get_db)) -> OrderRead:
    result = update_order_status(db, order_number, payload.status)
    if result is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    return OrderRead(**result)


@router.get("/admin/orders/summary", response_model=AdminOrderSummaryRead)
def admin_order_summary(db: Session = Depends(get_db)) -> AdminOrderSummaryRead:
    return AdminOrderSummaryRead(**build_order_summary(db, repo_root=settings.repo_root))
