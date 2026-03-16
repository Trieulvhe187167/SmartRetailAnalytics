from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.recommendation import RecommendationSectionRead
from app.services.analytics import _load_transactions, get_country_insights
from app.services.churn import predict_churn
from app.services.customer_profile import _load_customer_clusters, _load_customer_model_data
from app.services.recommendations import get_cart_recommendations


def _recent_purchases(customer_id: str, limit: int = 5) -> list[dict]:
    grouped: dict[str, dict] = {}
    for row in _load_transactions():
        if str(row["customer_id"]) != customer_id:
            continue
        bucket = grouped.setdefault(
            row["invoice_no"],
            {
                "invoice_no": row["invoice_no"],
                "invoice_date": row["invoice_date"],
                "order_total": 0.0,
                "item_count": 0,
                "stock_codes": [],
            },
        )
        bucket["order_total"] += row["line_total"]
        bucket["item_count"] += row["quantity"]
        if row["stock_code"] not in bucket["stock_codes"]:
            bucket["stock_codes"].append(row["stock_code"])
    orders = list(grouped.values())
    orders.sort(key=lambda item: item["invoice_date"], reverse=True)
    for order in orders:
        order["order_total"] = round(order["order_total"], 2)
    return orders[:limit]


def get_customer_360(db: Session, customer_id: str, recent_limit: int = 5) -> dict | None:
    cluster_row = _load_customer_clusters().get(customer_id)
    model_row = _load_customer_model_data().get(customer_id)
    if cluster_row is None or model_row is None:
        return None

    country = cluster_row.get("Country") or model_row.get("Country")
    recent_orders = _recent_purchases(customer_id=customer_id, limit=recent_limit)
    recent_codes = recent_orders[0]["stock_codes"] if recent_orders else []

    churn_prediction = predict_churn(customer_id=customer_id)
    recommendation_sections = []
    if recent_codes:
        cart_result = get_cart_recommendations(
            db,
            stock_codes=recent_codes,
            country=country,
            customer_id=customer_id,
            min_confidence=0.0,
            min_lift=0.0,
            limit=6,
        )
        recommendation_sections.extend(cart_result.get("sections", []))

    country_insights = get_country_insights(db, country=country) if country else None
    if country_insights and country_insights["top_products"]:
        recommendation_sections.append(
            RecommendationSectionRead(
                title="Popular in your country",
                items=[
                    {
                        "stock_code": item["stock_code"],
                        "name": item["description"],
                        "description": item["description"],
                        "image_url": item.get("image_url"),
                        "unit_price": None,
                        "source": "country_top_products",
                        "score": item["revenue"],
                        "reason": f"Top-selling product in {country}",
                        "confidence": None,
                        "lift": None,
                    }
                    for item in country_insights["top_products"][:6]
                ],
            ).model_dump()
        )

    return {
        "customer_id": customer_id,
        "country": country,
        "rfm": {
            "recency": float(model_row["Recency"]),
            "frequency": float(model_row["Frequency"]),
            "monetary": float(model_row["Monetary"]),
            "avg_order_value": float(model_row["AvgOrderValue"]),
            "avg_basket_size": float(model_row["AvgBasketSize"]),
        },
        "segment": {
            "cluster_id": int(cluster_row["Cluster"]),
            "cluster_name": cluster_row["ClusterName"],
        },
        "churn_prediction": churn_prediction,
        "recent_purchases": recent_orders,
        "recommendations": recommendation_sections,
    }
