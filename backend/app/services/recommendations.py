from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.product import Product


def _normalize_country(country: str | None) -> str | None:
    if not country:
        return None
    return country.strip().lower().replace(" ", "_")


def _split_codes(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split("|") if part.strip()]


def _split_descriptions(value: str | None) -> list[str]:
    if not value:
        return []
    descriptions = []
    for part in value.split("|"):
        cleaned = part.strip()
        if not cleaned:
            continue
        if ":" in cleaned:
            descriptions.append(cleaned.split(":", 1)[1].strip())
        else:
            descriptions.append(cleaned)
    return descriptions


@lru_cache(maxsize=1)
def _load_global_rules() -> list[dict]:
    path = settings.rules_global_path
    if path is None or not path.exists():
        return []
    return _load_rules_file(path)


@lru_cache(maxsize=8)
def _load_country_rules(country_key: str) -> list[dict]:
    rules_dir = settings.rules_by_country_dir
    if rules_dir is None:
        return []
    path = rules_dir / f"{country_key}.csv"
    if not path.exists():
        return []
    return _load_rules_file(path)


def _load_rules_file(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append(
                {
                    "scope": row.get("scope") or "global",
                    "country": row.get("country"),
                    "antecedents": _split_codes(row.get("antecedents")),
                    "consequents": _split_codes(row.get("consequents")),
                    "antecedent_descriptions": _split_descriptions(row.get("antecedent_descriptions")),
                    "consequent_descriptions": _split_descriptions(row.get("consequent_descriptions")),
                    "support": float(row.get("support") or 0.0),
                    "confidence": float(row.get("confidence") or 0.0),
                    "lift": float(row.get("lift") or 0.0),
                    "business_explanation": row.get("business_explanation") or "",
                }
            )
    return rows


@lru_cache(maxsize=1)
def _load_customer_segments() -> dict[str, dict[str, str]]:
    path = settings.customers_with_cluster_path
    if path is None or not path.exists():
        return {}
    rows: dict[str, dict[str, str]] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            customer_id = (row.get("CustomerID") or "").strip()
            if customer_id:
                rows[customer_id] = row
    return rows


@lru_cache(maxsize=1)
def _load_top_products_by_cluster() -> dict[str, list[dict]]:
    path = settings.top_products_by_cluster_path
    if path is None or not path.exists():
        return {}
    rows: dict[str, list[dict]] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            key = str(row.get("Cluster") or "").strip()
            rows.setdefault(key, []).append(row)
    return rows


@lru_cache(maxsize=1)
def _load_top_products_by_country_cluster() -> dict[tuple[str, str], list[dict]]:
    path = settings.top_products_by_country_cluster_path
    if path is None or not path.exists():
        return {}
    rows: dict[tuple[str, str], list[dict]] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            country = (row.get("Country") or "").strip().lower()
            cluster = str(row.get("Cluster") or "").strip()
            rows.setdefault((country, cluster), []).append(row)
    return rows


def _build_product_lookup(db: Session, stock_codes: set[str]) -> dict[str, Product]:
    if not stock_codes:
        return {}
    return {
        product.stock_code: product
        for product in db.execute(select(Product).where(Product.stock_code.in_(sorted(stock_codes)))).scalars().all()
    }


def _resolve_customer_context(customer_id: str | None, country: str | None) -> dict[str, str | None]:
    context_country = country
    cluster = None
    cluster_name = None
    if customer_id:
        customer = _load_customer_segments().get(customer_id)
        if customer:
            context_country = context_country or customer.get("Country")
            cluster = customer.get("Cluster")
            cluster_name = customer.get("ClusterName")
    return {
        "customer_id": customer_id,
        "country": context_country,
        "cluster": cluster,
        "cluster_name": cluster_name,
    }


def _score_rule(rule: dict) -> float:
    return round((rule["confidence"] * 100.0) + (rule["lift"] * 2.0), 2)


def _select_rule_recommendations(
    trigger_codes: set[str],
    *,
    country: str | None,
    min_confidence: float,
    min_lift: float,
) -> list[dict]:
    selected: dict[str, dict] = {}

    country_key = _normalize_country(country)
    rule_sources: list[tuple[str, list[dict]]] = []
    if country_key:
        rule_sources.append(("country_rule", _load_country_rules(country_key)))
    rule_sources.append(("global_rule", _load_global_rules()))

    for source_name, rules in rule_sources:
        for rule in rules:
            antecedents = set(rule["antecedents"])
            if not antecedents or not antecedents.issubset(trigger_codes):
                continue
            if rule["confidence"] < min_confidence or rule["lift"] < min_lift:
                continue

            for index, code in enumerate(rule["consequents"]):
                if code in trigger_codes:
                    continue
                existing = selected.get(code)
                candidate = {
                    "stock_code": code,
                    "source": source_name,
                    "score": _score_rule(rule),
                    "reason": rule["business_explanation"] or f"Basket match: {' + '.join(sorted(antecedents))} -> {code}",
                    "confidence": rule["confidence"],
                    "lift": rule["lift"],
                    "description_hint": rule["consequent_descriptions"][index] if index < len(rule["consequent_descriptions"]) else code,
                }
                if existing is None or candidate["score"] > existing["score"]:
                    selected[code] = candidate
    return sorted(selected.values(), key=lambda item: item["score"], reverse=True)


def _select_segment_recommendations(
    *,
    country: str | None,
    cluster: str | None,
    exclude_codes: set[str],
) -> list[dict]:
    if not cluster:
        return []

    selected: list[dict] = []
    country_key = (country or "").strip().lower()
    country_cluster_rows = _load_top_products_by_country_cluster().get((country_key, cluster), [])
    cluster_rows = _load_top_products_by_cluster().get(cluster, [])

    for source_name, rows in (("country_cluster_top_products", country_cluster_rows), ("cluster_top_products", cluster_rows)):
        for row in rows:
            stock_code = (row.get("StockCode") or "").strip()
            if not stock_code or stock_code in exclude_codes or any(item["stock_code"] == stock_code for item in selected):
                continue
            rank = int(float(row.get("Rank") or 999))
            selected.append(
                {
                    "stock_code": stock_code,
                    "source": source_name,
                    "score": round(100.0 - rank, 2),
                    "reason": f"Top product for Country={row.get('Country', country)} Cluster={row.get('ClusterName')}",
                    "confidence": None,
                    "lift": None,
                    "description_hint": (row.get("Description") or stock_code).strip(),
                }
            )
    return selected


def _materialize_items(db: Session, raw_items: list[dict], limit: int) -> list[dict]:
    lookup = _build_product_lookup(db, {item["stock_code"] for item in raw_items})
    items: list[dict] = []
    for raw in raw_items:
        product = lookup.get(raw["stock_code"])
        if product is None:
            items.append(
                {
                    "stock_code": raw["stock_code"],
                    "name": raw.get("description_hint") or raw["stock_code"],
                    "description": raw.get("description_hint") or raw["stock_code"],
                    "image_url": None,
                    "unit_price": None,
                    "source": raw["source"],
                    "score": raw["score"],
                    "reason": raw["reason"],
                    "confidence": raw.get("confidence"),
                    "lift": raw.get("lift"),
                }
            )
        else:
            items.append(
                {
                    "stock_code": product.stock_code,
                    "name": product.name,
                    "description": product.description,
                    "image_url": product.image_url,
                    "unit_price": product.unit_price,
                    "source": raw["source"],
                    "score": raw["score"],
                    "reason": raw["reason"],
                    "confidence": raw.get("confidence"),
                    "lift": raw.get("lift"),
                }
            )
        if len(items) >= limit:
            break
    return items


def get_product_recommendations(
    db: Session,
    *,
    stock_code: str,
    country: str | None,
    customer_id: str | None,
    min_confidence: float,
    min_lift: float,
    limit: int,
) -> dict:
    context = _resolve_customer_context(customer_id=customer_id, country=country)
    trigger_codes = {unquote(stock_code)}
    rule_items = _select_rule_recommendations(
        trigger_codes,
        country=context["country"],
        min_confidence=min_confidence,
        min_lift=min_lift,
    )
    segment_items = _select_segment_recommendations(
        country=context["country"],
        cluster=context["cluster"],
        exclude_codes=trigger_codes,
    )
    return {
        "context": {
            "stock_code": stock_code,
            "country": context["country"],
            "customer_id": context["customer_id"],
            "cluster": context["cluster"],
            "cluster_name": context["cluster_name"],
        },
        "sections": [
            {
                "title": "Customers also bought",
                "items": _materialize_items(db, rule_items, limit),
            },
            {
                "title": "Best with this product",
                "items": _materialize_items(db, segment_items, limit),
            },
        ],
    }


def get_cart_recommendations(
    db: Session,
    *,
    stock_codes: list[str],
    country: str | None,
    customer_id: str | None,
    min_confidence: float,
    min_lift: float,
    limit: int,
) -> dict:
    context = _resolve_customer_context(customer_id=customer_id, country=country)
    trigger_codes = {unquote(code) for code in stock_codes}
    rule_items = _select_rule_recommendations(
        trigger_codes,
        country=context["country"],
        min_confidence=min_confidence,
        min_lift=min_lift,
    )
    segment_items = _select_segment_recommendations(
        country=context["country"],
        cluster=context["cluster"],
        exclude_codes=trigger_codes,
    )
    return {
        "context": {
            "country": context["country"],
            "customer_id": context["customer_id"],
            "cluster": context["cluster"],
            "cluster_name": context["cluster_name"],
            "cart_size": len(trigger_codes),
        },
        "sections": [
            {
                "title": "Frequently bought together",
                "items": _materialize_items(db, rule_items, limit),
            },
            {
                "title": "Recommended for your segment",
                "items": _materialize_items(db, segment_items, limit),
            },
        ],
    }
