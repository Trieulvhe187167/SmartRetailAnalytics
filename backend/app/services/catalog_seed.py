from __future__ import annotations

import csv
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import median

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.services.product_media import build_product_image_url


def _to_money(value: str) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass
class ProductAccumulator:
    stock_code: str
    name: str
    description: str
    unit_prices: list[Decimal] = field(default_factory=list)
    countries: set[str] = field(default_factory=set)
    total_revenue: Decimal = Decimal("0.00")
    total_quantity: int = 0
    order_lines: int = 0


def load_product_seed_rows(csv_path: Path) -> list[dict]:
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing source file: {csv_path}")

    products: dict[str, ProductAccumulator] = {}
    with csv_path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            stock_code = (row.get("StockCode") or "").strip()
            description = (row.get("Description") or "").strip()
            if not stock_code or not description:
                continue

            unit_price = _to_money(row["UnitPrice"])
            revenue = _to_money(row["LineTotal"])
            country = (row.get("Country") or "").strip()
            quantity = int(float(row["Quantity"]))

            if stock_code not in products:
                products[stock_code] = ProductAccumulator(
                    stock_code=stock_code,
                    name=description,
                    description=description,
                )

            product = products[stock_code]
            product.unit_prices.append(unit_price)
            if country:
                product.countries.add(country)
            product.total_revenue += revenue
            product.total_quantity += quantity
            product.order_lines += 1

    ranked = sorted(products.values(), key=lambda item: (item.total_revenue, item.order_lines), reverse=True)
    top_n = max(1, len(ranked) // 10)
    best_seller_codes = {item.stock_code for item in ranked[:top_n]}

    rows = []
    for item in ranked:
        median_price = Decimal(str(median([float(price) for price in item.unit_prices]))).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
        rating = 4.6 if item.stock_code in best_seller_codes else 4.1
        rows.append(
            {
                "stock_code": item.stock_code,
                "name": item.name,
                "description": item.description,
                "unit_price": median_price,
                "image_url": build_product_image_url(item.stock_code),
                "rating": rating,
                "review_count": item.order_lines,
                "is_best_seller": item.stock_code in best_seller_codes,
                "countries_available": sorted(item.countries),
                "source": "derived_from_transactions",
            }
        )
    return rows


def seed_products(db: Session, csv_path: Path, reset: bool = False) -> dict[str, int]:
    rows = load_product_seed_rows(csv_path)

    if reset:
        db.execute(delete(Product))
        db.commit()

    existing = {product.stock_code: product for product in db.execute(select(Product)).scalars().all()}

    inserted = 0
    updated = 0
    for row in rows:
        product = existing.get(row["stock_code"])
        if product is None:
            db.add(Product(**row))
            inserted += 1
            continue

        product.name = row["name"]
        product.description = row["description"]
        product.unit_price = row["unit_price"]
        product.image_url = row["image_url"]
        product.rating = row["rating"]
        product.review_count = row["review_count"]
        product.is_best_seller = row["is_best_seller"]
        product.countries_available = row["countries_available"]
        product.source = row["source"]
        updated += 1

    db.commit()
    total_products = len(db.execute(select(Product.id)).all())
    return {
        "inserted": inserted,
        "updated": updated,
        "total_products": total_products,
    }
