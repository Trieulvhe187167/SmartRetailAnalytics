from __future__ import annotations

import csv
from functools import lru_cache
from typing import Any

from app.core.config import settings


@lru_cache(maxsize=1)
def _load_customer_model_rows() -> dict[str, dict[str, str]]:
    path = settings.customer_model_data_path
    if path is None or not path.exists():
        return {}
    rows: dict[str, dict[str, str]] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            customer_id = (row.get("CustomerID") or "").strip()
            if customer_id:
                rows[customer_id] = row
    return rows


@lru_cache(maxsize=1)
def _load_business_insights() -> list[str]:
    path = settings.business_insights_path
    if path is None or not path.exists():
        return []
    lines: list[str] = []
    with path.open("r", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            text = (row.get("business_insight") or "").strip()
            if text:
                lines.append(text)
    return lines


@lru_cache(maxsize=1)
def _load_model_artifact() -> tuple[Any | None, str | None]:
    path = settings.best_model_path
    if path is None or not path.exists():
        return None, "Model artifact not found."

    try:
        import joblib  # type: ignore
    except Exception as exc:  # pragma: no cover
        return None, f"joblib unavailable: {exc}"

    try:
        model = joblib.load(path)
        return model, None
    except Exception as exc:  # pragma: no cover
        return None, f"Unable to load model artifact: {exc}"


def _feature_snapshot_from_row(row: dict[str, str]) -> dict:
    return {
        "country": row["Country"],
        "recency": float(row["Recency"]),
        "frequency": float(row["Frequency"]),
        "monetary": float(row["Monetary"]),
        "avg_order_value": float(row["AvgOrderValue"]),
        "avg_basket_size": float(row["AvgBasketSize"]),
    }


def _heuristic_probability(features: dict) -> float:
    recency_score = min(features["recency"] / 365.0, 1.0) * 0.62
    frequency_penalty = 0.12 if features["frequency"] <= 1 else 0.07 if features["frequency"] <= 3 else -0.04
    monetary_penalty = 0.10 if features["monetary"] < 250 else 0.05 if features["monetary"] < 750 else -0.03
    basket_penalty = 0.06 if features["avg_basket_size"] < 6 else 0.02 if features["avg_basket_size"] < 12 else -0.02
    value_bonus = -0.05 if features["avg_order_value"] >= 500 else 0.03
    score = 0.08 + recency_score + frequency_penalty + monetary_penalty + basket_penalty + value_bonus
    return round(max(0.01, min(score, 0.99)), 4)


def _label_from_probability(probability: float) -> str:
    if probability >= 0.7:
        return "High"
    if probability >= 0.35:
        return "Medium"
    return "Low"


def _top_factors(features: dict) -> list[dict]:
    factors = []
    recency = features["recency"]
    frequency = features["frequency"]
    monetary = features["monetary"]
    basket = features["avg_basket_size"]
    order_value = features["avg_order_value"]

    factors.append(
        {
            "feature": "Recency",
            "impact": "positive" if recency >= 90 else "negative",
            "magnitude": round(min(recency / 365.0, 1.0), 2),
            "detail": "Long inactivity raises churn risk." if recency >= 90 else "Recent activity lowers churn risk.",
        }
    )
    factors.append(
        {
            "feature": "Frequency",
            "impact": "positive" if frequency <= 2 else "negative",
            "magnitude": round(min(abs(4 - frequency) / 4.0, 1.0), 2),
            "detail": "Low repeat purchase frequency raises churn risk." if frequency <= 2 else "Repeat purchases indicate retention.",
        }
    )
    factors.append(
        {
            "feature": "Monetary",
            "impact": "positive" if monetary < 500 else "negative",
            "magnitude": round(min(abs(1000 - monetary) / 1000.0, 1.0), 2),
            "detail": "Lower customer value is associated with higher churn." if monetary < 500 else "Higher spend usually signals stronger retention.",
        }
    )
    factors.append(
        {
            "feature": "AvgBasketSize",
            "impact": "positive" if basket < 8 else "negative",
            "magnitude": round(min(abs(12 - basket) / 12.0, 1.0), 2),
            "detail": "Smaller baskets reduce engagement depth." if basket < 8 else "Larger baskets suggest broader product attachment.",
        }
    )
    factors.append(
        {
            "feature": "AvgOrderValue",
            "impact": "positive" if order_value < 200 else "negative",
            "magnitude": round(min(abs(400 - order_value) / 400.0, 1.0), 2),
            "detail": "Low order value can signal weaker commitment." if order_value < 200 else "Higher order value supports retention.",
        }
    )
    factors.sort(key=lambda item: item["magnitude"], reverse=True)
    return factors[:4]


def _recommended_action(label: str) -> str:
    if label == "High":
        return "Issue a win-back voucher, trigger remarketing, and consider manual outreach."
    if label == "Medium":
        return "Send personalized offers and cross-sell recommendations within the next campaign window."
    return "Maintain loyalty messaging and keep premium or bundle recommendations active."


def _predict_with_model(features: dict) -> tuple[float | None, list[str]]:
    model, error = _load_model_artifact()
    warnings: list[str] = []
    if error:
        warnings.append(error)
        return None, warnings

    try:
        import pandas as pd  # type: ignore
    except Exception as exc:  # pragma: no cover
        warnings.append(f"pandas unavailable: {exc}")
        return None, warnings

    try:
        frame = pd.DataFrame(
            [
                {
                    "Country": features["country"],
                    "Recency": features["recency"],
                    "Frequency": features["frequency"],
                    "Monetary": features["monetary"],
                    "AvgOrderValue": features["avg_order_value"],
                    "AvgBasketSize": features["avg_basket_size"],
                }
            ]
        )
        if hasattr(model, "predict_proba"):
            probability = float(model.predict_proba(frame)[0][1])
            return round(probability, 4), warnings
        if hasattr(model, "predict"):
            label = int(model.predict(frame)[0])
            return (0.85 if label == 1 else 0.15), warnings
        warnings.append("Model does not expose predict or predict_proba.")
        return None, warnings
    except Exception as exc:  # pragma: no cover
        warnings.append(f"Model inference failed: {exc}")
        return None, warnings


def predict_churn(*, customer_id: str | None = None, features: dict | None = None) -> dict:
    warnings = [
        "Demo prediction only: churn label in the training data is derived from Recency, so leakage risk remains.",
    ]
    resolved_customer_id = customer_id
    if features is None:
        if customer_id is None:
            raise ValueError("Either customer_id or features must be provided.")
        row = _load_customer_model_rows().get(customer_id)
        if row is None:
            raise ValueError("Customer not found in customer_model_data.csv.")
        features = _feature_snapshot_from_row(row)
    probability, model_warnings = _predict_with_model(features)
    warnings.extend(model_warnings)

    source = "model" if probability is not None else "heuristic"
    if probability is None:
        probability = _heuristic_probability(features)

    label = _label_from_probability(probability)
    warnings.extend(_load_business_insights()[:2])
    return {
        "customer_id": resolved_customer_id,
        "probability": round(probability, 4),
        "label": label,
        "source": source,
        "top_factors": _top_factors(features),
        "recommended_action": _recommended_action(label),
        "warnings": warnings,
        "feature_snapshot": features,
    }
