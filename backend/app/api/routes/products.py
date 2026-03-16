from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.product import Product
from app.schemas.product import ProductListResponse, ProductRead
from app.services.product_media import build_product_placeholder_svg

router = APIRouter()


@router.get("/products", response_model=ProductListResponse)
def list_products(
    search: str | None = Query(default=None, description="Search by stock code or product name."),
    limit: int = Query(default=24, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> ProductListResponse:
    filters = []
    if search:
        pattern = f"%{search.strip()}%"
        filters.append(or_(Product.stock_code.ilike(pattern), Product.name.ilike(pattern)))

    query = select(Product)
    count_query = select(func.count(Product.id))
    if filters:
        query = query.where(*filters)
        count_query = count_query.where(*filters)

    items = db.execute(
        query.order_by(Product.is_best_seller.desc(), Product.name.asc()).offset(offset).limit(limit)
    ).scalars().all()
    total = db.execute(count_query).scalar_one()
    return ProductListResponse(items=[ProductRead.model_validate(item) for item in items], total=total)


@router.get("/products/{stock_code}", response_model=ProductRead)
def get_product(stock_code: str, db: Session = Depends(get_db)) -> ProductRead:
    product = db.execute(select(Product).where(Product.stock_code == stock_code)).scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    return ProductRead.model_validate(product)


@router.get("/products/{stock_code}/image")
def get_product_image(stock_code: str, db: Session = Depends(get_db)) -> Response:
    product = db.execute(select(Product).where(Product.stock_code == stock_code)).scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")

    svg = build_product_placeholder_svg(stock_code=product.stock_code, product_name=product.name)
    return Response(content=svg, media_type="image/svg+xml")
