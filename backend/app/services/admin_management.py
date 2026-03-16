from __future__ import annotations

import csv
from collections import defaultdict
from decimal import Decimal

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.services.checkout import get_order_by_number


def _money(value: Decimal | int | float | str) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"))


def list_admin_products(db: Session, *, search: str | None = None, limit: int = 50, offset: int = 0) -> tuple[list[Product], int]:
    query = select(Product)
    count_query = select(func.count(Product.id))
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(Product.stock_code.ilike(pattern) | Product.name.ilike(pattern))
        count_query = count_query.where(Product.stock_code.ilike(pattern) | Product.name.ilike(pattern))
    items = db.execute(query.order_by(Product.updated_at.desc()).offset(offset).limit(limit)).scalars().all()
    total = db.execute(count_query).scalar_one()
    return items, total


def create_admin_product(db: Session, payload: dict) -> Product:
    existing = db.execute(select(Product).where(Product.stock_code == payload["stock_code"])).scalar_one_or_none()
    if existing is not None:
        raise ValueError("Product with this stock code already exists.")
    product = Product(**payload)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_admin_product(db: Session, stock_code: str, payload: dict) -> Product | None:
    product = db.execute(select(Product).where(Product.stock_code == stock_code)).scalar_one_or_none()
    if product is None:
        return None
    for key, value in payload.items():
        setattr(product, key, value)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def delete_admin_product(db: Session, stock_code: str) -> bool:
    product = db.execute(select(Product).where(Product.stock_code == stock_code)).scalar_one_or_none()
    if product is None:
        return False
    db.execute(update(OrderItem).where(OrderItem.product_id == product.id).values(product_id=None))
    db.delete(product)
    db.commit()
    return True


def _load_customer_segments_map(repo_root) -> dict[str, str]:
    path = repo_root / "output_segmentation" / "customers_with_cluster.csv"
    if not path.exists():
        return {}
    mapping: dict[str, str] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            customer_id = (row.get("CustomerID") or "").strip()
            if customer_id:
                mapping[customer_id] = (row.get("ClusterName") or "Unknown").strip() or "Unknown"
    return mapping


def list_admin_orders(
    db: Session,
    *,
    repo_root,
    status: str | None = None,
    country: str | None = None,
    segment: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict], int]:
    segment_map = _load_customer_segments_map(repo_root)
    query = select(Order).order_by(Order.created_at.desc())
    if status:
        query = query.where(Order.status == status)
    if country:
        query = query.where(Order.country == country)

    orders = db.execute(query).scalars().all()
    serialized = []
    for order in orders:
        item = get_order_by_number(db, order.order_number)
        if item is None:
            continue
        item["segment_name"] = segment_map.get(order.customer_id or "", "Guest / Unknown")
        if segment and item["segment_name"] != segment:
            continue
        serialized.append(item)
    total = len(serialized)
    return serialized[offset:offset + limit], total


def update_order_status(db: Session, order_number: str, status: str) -> dict | None:
    order = db.execute(select(Order).where(Order.order_number == order_number)).scalar_one_or_none()
    if order is None:
        return None
    order.status = status
    db.add(order)
    db.commit()
    return get_order_by_number(db, order_number)


def build_order_summary(db: Session, *, repo_root) -> dict:
    orders = db.execute(select(Order)).scalars().all()
    segment_map = _load_customer_segments_map(repo_root)

    total_orders = len(orders)
    total_revenue = _money(sum(Decimal(str(order.grand_total)) for order in orders) if orders else Decimal("0.00"))

    status_buckets: dict[str, dict] = defaultdict(lambda: {"count": 0, "revenue": Decimal("0.00")})
    country_buckets: dict[str, dict] = defaultdict(lambda: {"count": 0, "revenue": Decimal("0.00")})
    segment_buckets: dict[str, dict] = defaultdict(lambda: {"count": 0, "revenue": Decimal("0.00")})

    for order in orders:
        revenue = Decimal(str(order.grand_total))
        status_buckets[order.status]["count"] += 1
        status_buckets[order.status]["revenue"] += revenue
        country_buckets[order.country]["count"] += 1
        country_buckets[order.country]["revenue"] += revenue
        segment_label = segment_map.get(order.customer_id or "", "Guest / Unknown")
        segment_buckets[segment_label]["count"] += 1
        segment_buckets[segment_label]["revenue"] += revenue

    def _serialize(buckets: dict[str, dict]) -> list[dict]:
        rows = []
        for label, value in buckets.items():
            rows.append(
                {
                    "label": label,
                    "count": value["count"],
                    "revenue": _money(value["revenue"]),
                }
            )
        rows.sort(key=lambda item: (-item["count"], str(item["label"])))
        return rows

    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "status_breakdown": _serialize(status_buckets),
        "country_breakdown": _serialize(country_buckets),
        "segment_breakdown": _serialize(segment_buckets),
    }
