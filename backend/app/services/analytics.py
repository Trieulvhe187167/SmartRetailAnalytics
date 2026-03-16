from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date, datetime
from functools import lru_cache

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.product import Product
from app.services.recommendations import _load_country_rules, _load_global_rules, _normalize_country


@lru_cache(maxsize=1)
def _load_transactions() -> list[dict]:
    path = settings.clean_transactions_path
    if path is None or not path.exists():
        return []

    rows: list[dict] = []
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            invoice_date = datetime.strptime(row["InvoiceDate"], "%Y-%m-%d %H:%M:%S")
            rows.append(
                {
                    "invoice_no": row["InvoiceNo"],
                    "stock_code": row["StockCode"],
                    "description": row["Description"],
                    "quantity": int(float(row["Quantity"])),
                    "invoice_date": invoice_date,
                    "customer_id": row["CustomerID"],
                    "country": row["Country"],
                    "line_total": float(row["LineTotal"]),
                }
            )
    return rows


@lru_cache(maxsize=1)
def _load_cluster_summary() -> list[dict]:
    path = settings.cluster_summary_path
    if path is None or not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


@lru_cache(maxsize=1)
def _load_cluster_profiles() -> dict[int, dict]:
    path = settings.cluster_profile_path
    if path is None or not path.exists():
        return {}
    profiles: dict[int, dict] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            profiles[int(row["Cluster"])] = row
    return profiles


@lru_cache(maxsize=1)
def _load_marketing_actions() -> dict[str, str]:
    path = settings.repo_root / "output_segmentation" / "marketing_actions.csv"
    if not path.exists():
        return {}
    actions: dict[str, str] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            actions[(row.get("ClusterName") or "").strip()] = (row.get("SuggestedAction") or "").strip()
    return actions


@lru_cache(maxsize=1)
def _load_customers_with_cluster() -> list[dict]:
    path = settings.customers_with_cluster_path
    if path is None or not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


@lru_cache(maxsize=1)
def _load_top_products_by_cluster() -> dict[int, list[dict]]:
    path = settings.top_products_by_cluster_path
    if path is None or not path.exists():
        return {}
    grouped: dict[int, list[dict]] = defaultdict(list)
    with path.open("r", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            grouped[int(row["Cluster"])].append(row)
    return grouped


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()


def _filter_transactions(country: str | None = None, date_from: str | None = None, date_to: str | None = None) -> list[dict]:
    start = _parse_date(date_from)
    end = _parse_date(date_to)
    rows = []
    for row in _load_transactions():
        row_date = row["invoice_date"].date()
        if country and row["country"] != country:
            continue
        if start and row_date < start:
            continue
        if end and row_date > end:
            continue
        rows.append(row)
    return rows


def _product_lookup(db: Session, stock_codes: set[str]) -> dict[str, Product]:
    if not stock_codes:
        return {}
    return {
        product.stock_code: product
        for product in db.execute(select(Product).where(Product.stock_code.in_(sorted(stock_codes)))).scalars().all()
    }


def _aggregate_top_products(db: Session, rows: list[dict], limit: int = 10) -> list[dict]:
    grouped: dict[tuple[str, str], dict] = {}
    for row in rows:
        key = (row["stock_code"], row["description"])
        bucket = grouped.setdefault(
            key,
            {
                "stock_code": row["stock_code"],
                "description": row["description"],
                "revenue": 0.0,
                "quantity": 0,
                "order_lines": 0,
            },
        )
        bucket["revenue"] += row["line_total"]
        bucket["quantity"] += row["quantity"]
        bucket["order_lines"] += 1

    sorted_rows = sorted(grouped.values(), key=lambda item: (item["revenue"], item["quantity"]), reverse=True)[:limit]
    lookup = _product_lookup(db, {item["stock_code"] for item in sorted_rows})
    for item in sorted_rows:
        product = lookup.get(item["stock_code"])
        item["image_url"] = product.image_url if product else None
        item["revenue"] = round(item["revenue"], 2)
    return sorted_rows


def _aggregate_country_metrics(rows: list[dict], limit: int = 10) -> list[dict]:
    grouped: dict[str, dict] = {}
    for row in rows:
        country = row["country"]
        bucket = grouped.setdefault(country, {"country": country, "revenue": 0.0, "orders": set(), "customers": set()})
        bucket["revenue"] += row["line_total"]
        bucket["orders"].add(row["invoice_no"])
        bucket["customers"].add(row["customer_id"])

    metrics = []
    for item in grouped.values():
        metrics.append(
            {
                "country": item["country"],
                "revenue": round(item["revenue"], 2),
                "orders": len(item["orders"]),
                "customers": len(item["customers"]),
            }
        )
    return sorted(metrics, key=lambda item: item["revenue"], reverse=True)[:limit]


def _segment_distribution(country: str | None = None) -> list[dict]:
    if not country:
        return [
            {
                "cluster_id": int(row["Cluster"]),
                "cluster_name": row["ClusterName"],
                "count": int(float(row["Count"])),
                "percentage": round(float(row["Percentage"]), 2),
            }
            for row in _load_cluster_summary()
        ]

    filtered = [row for row in _load_customers_with_cluster() if row.get("Country") == country]
    total = len(filtered)
    grouped: dict[tuple[int, str], int] = defaultdict(int)
    for row in filtered:
        grouped[(int(row["Cluster"]), row["ClusterName"])] += 1
    distribution = []
    for (cluster_id, cluster_name), count in sorted(grouped.items(), key=lambda item: item[0][0]):
        distribution.append(
            {
                "cluster_id": cluster_id,
                "cluster_name": cluster_name,
                "count": count,
                "percentage": round((count / total) * 100.0, 2) if total else 0.0,
            }
        )
    return distribution


def get_country_options() -> list[dict]:
    grouped: dict[str, int] = defaultdict(int)
    for row in _load_transactions():
        grouped[row["country"]] += 1
    return [
        {"country": country, "transaction_count": count}
        for country, count in sorted(grouped.items(), key=lambda item: (-item[1], item[0]))
    ]


def get_dashboard(db: Session, country: str | None = None, date_from: str | None = None, date_to: str | None = None) -> dict:
    rows = _filter_transactions(country=country, date_from=date_from, date_to=date_to)
    total_revenue = round(sum(row["line_total"] for row in rows), 2)
    orders = {row["invoice_no"] for row in rows}
    customers = {row["customer_id"] for row in rows}
    country_metrics = _aggregate_country_metrics(rows, limit=10)
    return {
        "filters": {
            "country": country,
            "date_from": date_from,
            "date_to": date_to,
        },
        "kpis": {
            "total_revenue": total_revenue,
            "total_orders": len(orders),
            "total_customers": len(customers),
            "top_countries": [item["country"] for item in country_metrics[:5]],
        },
        "revenue_by_country": country_metrics,
        "top_products": _aggregate_top_products(db, rows, limit=10),
        "segment_distribution": _segment_distribution(country=country),
    }


def _top_bundle_rows(country: str) -> tuple[list[dict], str]:
    country_key = _normalize_country(country)
    rules = _load_country_rules(country_key) if country_key else []
    if rules:
        return rules, "country_rule"
    return _load_global_rules(), "global_rule"


def _build_marketing_recommendation(country: str, top_products: list[dict], bundles: list[dict], segments: list[dict]) -> str:
    parts: list[str] = []
    if top_products:
        parts.append(f"In {country}, {top_products[0]['description']} is the current hero product by revenue.")
    if segments:
        top_segment = max(segments, key=lambda item: item["count"])
        action = _load_marketing_actions().get(top_segment["cluster_name"])
        if action:
            parts.append(f"The largest segment is {top_segment['cluster_name']}; prioritize: {action}")
    if bundles:
        first = bundles[0]
        ant = " + ".join(first["antecedents"])
        con = " + ".join(first["consequents"])
        parts.append(f"Strongest bundle signal is {ant} -> {con} with lift {first['lift']:.2f}.")
    if not parts:
        parts.append(f"Use global top sellers and generic bundle offers for {country} until more market-specific patterns are available.")
    return " ".join(parts)


def get_country_insights(db: Session, country: str) -> dict:
    rows = _filter_transactions(country=country)
    top_products = _aggregate_top_products(db, rows, limit=10)
    rules, rules_source = _top_bundle_rows(country)
    top_rules = sorted(rules, key=lambda item: (item["lift"], item["confidence"]), reverse=True)[:8]
    bundles = [
        {
            "antecedents": rule["antecedents"],
            "consequents": rule["consequents"],
            "support": round(rule["support"], 4),
            "confidence": round(rule["confidence"], 4),
            "lift": round(rule["lift"], 4),
            "reason": rule["business_explanation"],
            "source": rules_source,
        }
        for rule in top_rules
    ]
    segments = _segment_distribution(country=country)
    return {
        "country": country,
        "top_products": top_products,
        "top_bundles": bundles,
        "segment_distribution": segments,
        "marketing_recommendation": _build_marketing_recommendation(country, top_products, bundles, segments),
        "rules_source": rules_source,
    }


def get_segments_summary(db: Session) -> list[dict]:
    profiles = _load_cluster_profiles()
    top_by_cluster = _load_top_products_by_cluster()
    actions = _load_marketing_actions()
    summaries = []
    for cluster_id in sorted(profiles):
        row = profiles[cluster_id]
        top_products = []
        for product_row in top_by_cluster.get(cluster_id, [])[:5]:
            top_products.append(
                {
                    "stock_code": product_row["StockCode"],
                    "description": product_row["Description"],
                    "revenue": round(float(product_row["Revenue"]), 2),
                    "quantity": int(float(product_row["Quantity"])),
                    "order_lines": int(float(product_row["OrderLines"])),
                    "image_url": None,
                }
            )
        lookup = _product_lookup(db, {item["stock_code"] for item in top_products})
        for item in top_products:
            product = lookup.get(item["stock_code"])
            item["image_url"] = product.image_url if product else None

        summaries.append(
            {
                "cluster_id": cluster_id,
                "cluster_name": row["ClusterName"],
                "customer_count": int(float(row["CustomerCount"])),
                "customer_pct": round(float(row["CustomerPct"]), 2),
                "mean_recency": round(float(row["MeanRecency"]), 2),
                "mean_frequency": round(float(row["MeanFrequency"]), 2),
                "mean_monetary": round(float(row["MeanMonetary"]), 2),
                "mean_avg_order_value": round(float(row["MeanAvgOrderValue"]), 2),
                "mean_avg_basket_size": round(float(row["MeanAvgBasketSize"]), 2),
                "suggested_action": actions.get(row["ClusterName"]),
                "top_products": top_products,
            }
        )
    return summaries


def get_segment_detail(db: Session, cluster_id: int) -> dict | None:
    summaries = {item["cluster_id"]: item for item in get_segments_summary(db)}
    detail = summaries.get(cluster_id)
    if detail is None:
        return None

    country_counts: dict[str, int] = defaultdict(int)
    for row in _load_customers_with_cluster():
        if int(row["Cluster"]) == cluster_id:
            country_counts[row["Country"]] += 1
    detail["country_presence"] = [
        {"country": country, "customer_count": count}
        for country, count in sorted(country_counts.items(), key=lambda item: (-item[1], item[0]))[:10]
    ]
    return detail


def explore_basket_rules(stock_code: str, country: str | None, min_confidence: float, min_lift: float, limit: int) -> dict:
    rules_source = "global_rule"
    rules = _load_global_rules()
    if country:
        country_rules = _load_country_rules(_normalize_country(country))
        if country_rules:
            rules = country_rules
            rules_source = "country_rule"

    items = []
    for rule in rules:
        if stock_code not in rule["antecedents"]:
            continue
        if rule["confidence"] < min_confidence or rule["lift"] < min_lift:
            continue
        items.append(
            {
                "antecedents": rule["antecedents"],
                "consequents": rule["consequents"],
                "consequent_descriptions": rule["consequent_descriptions"],
                "support": round(rule["support"], 4),
                "confidence": round(rule["confidence"], 4),
                "lift": round(rule["lift"], 4),
                "reason": rule["business_explanation"],
                "source": rules_source,
            }
        )
    items.sort(key=lambda item: (item["lift"], item["confidence"]), reverse=True)
    return {
        "stock_code": stock_code,
        "country": country,
        "source": rules_source,
        "items": items[:limit],
    }
