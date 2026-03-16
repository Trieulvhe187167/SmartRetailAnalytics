from __future__ import annotations

import csv
from functools import lru_cache

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.order import Order
from app.models.user_account import UserAccount


@lru_cache(maxsize=1)
def _load_customer_clusters() -> dict[str, dict[str, str]]:
    path = settings.customers_with_cluster_path
    if path is None or not path.exists():
        return {}

    customers: dict[str, dict[str, str]] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            customer_id = (row.get("CustomerID") or "").strip()
            if customer_id:
                customers[customer_id] = row
    return customers


@lru_cache(maxsize=1)
def _load_customer_model_data() -> dict[str, dict[str, str]]:
    path = settings.customer_model_data_path
    if path is None or not path.exists():
        return {}

    customers: dict[str, dict[str, str]] = {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            customer_id = (row.get("CustomerID") or "").strip()
            if customer_id:
                customers[customer_id] = row
    return customers


def _to_float(value: str | None) -> float | None:
    if value in (None, ""):
        return None
    return float(value)


def _derive_churn_badge(customer_row: dict[str, str] | None) -> dict[str, float | str | None]:
    if customer_row is None:
        return {"score": None, "label": None}

    recency = _to_float(customer_row.get("Recency")) or 0.0
    churn_flag = int(float(customer_row.get("churn", "0"))) if customer_row.get("churn") else 0

    if recency >= 180:
        score = 0.92
    elif recency >= 90:
        score = 0.74
    elif recency >= 45:
        score = 0.41
    else:
        score = 0.14

    if churn_flag == 1 and score < 0.65:
        score = 0.65

    if score >= 0.7:
        label = "High"
    elif score >= 0.35:
        label = "Medium"
    else:
        label = "Low"
    return {"score": round(score, 2), "label": label}


def _apply_account_fields(
    account: UserAccount,
    *,
    email: str,
    country: str | None,
    address: str | None,
    customer_id: str | None,
) -> None:
    account.email = email
    if country is not None:
        account.country = country
    if address is not None:
        account.address = address
    if customer_id is not None:
        account.customer_id = customer_id


def _merge_duplicate_account(db: Session, *, target: UserAccount, duplicate: UserAccount) -> None:
    orders = db.execute(select(Order).where(Order.user_id == duplicate.id)).scalars().all()
    for order in orders:
        order.user_id = target.id
        db.add(order)
    db.delete(duplicate)


def upsert_demo_account(
    db: Session,
    *,
    email: str,
    country: str | None = None,
    address: str | None = None,
    customer_id: str | None = None,
) -> UserAccount:
    email_account = db.execute(select(UserAccount).where(UserAccount.email == email)).scalar_one_or_none()
    customer_account = None
    if customer_id is not None:
        customer_account = db.execute(select(UserAccount).where(UserAccount.customer_id == customer_id)).scalar_one_or_none()

    account: UserAccount | None
    if email_account and customer_account and email_account.id != customer_account.id:
        account = customer_account
        _merge_duplicate_account(db, target=account, duplicate=email_account)
    else:
        account = email_account or customer_account

    if account is None:
        account = UserAccount(
            email=email,
            country=country,
            address=address,
            customer_id=customer_id,
        )
        db.add(account)
    else:
        _apply_account_fields(
            account,
            email=email,
            country=country,
            address=address,
            customer_id=customer_id,
        )
        db.add(account)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        account = db.execute(select(UserAccount).where(UserAccount.email == email)).scalar_one_or_none()
        if account is None and customer_id is not None:
            account = db.execute(select(UserAccount).where(UserAccount.customer_id == customer_id)).scalar_one_or_none()

        if account is None:
            raise

        _apply_account_fields(
            account,
            email=email,
            country=country,
            address=address,
            customer_id=customer_id,
        )
        db.add(account)
        db.commit()

    db.refresh(account)
    return account


def build_customer_profile(account: UserAccount) -> dict:
    clusters = _load_customer_clusters()
    model_data = _load_customer_model_data()
    customer_id = account.customer_id or ""

    cluster_row = clusters.get(customer_id)
    model_row = model_data.get(customer_id)
    resolved_country = account.country or (cluster_row or {}).get("Country") or (model_row or {}).get("Country")

    return {
        "account": {
            "id": account.id,
            "email": account.email,
            "customer_id": account.customer_id,
            "country": resolved_country,
            "address": account.address,
        },
        "rfm": {
            "recency": _to_float((model_row or {}).get("Recency")),
            "frequency": _to_float((model_row or {}).get("Frequency")),
            "monetary": _to_float((model_row or {}).get("Monetary")),
            "avg_order_value": _to_float((model_row or {}).get("AvgOrderValue")),
            "avg_basket_size": _to_float((model_row or {}).get("AvgBasketSize")),
        },
        "segment": {
            "id": int((cluster_row or {}).get("Cluster")) if (cluster_row or {}).get("Cluster") not in (None, "") else None,
            "name": (cluster_row or {}).get("ClusterName"),
        },
        "churn": _derive_churn_badge(model_row),
    }
