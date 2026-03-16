from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.user_account import UserAccount
from app.services.checkout import create_order
from app.services.customer_profile import build_customer_profile, upsert_demo_account

DEMO_ACCOUNTS = [
    {
        "email": "vip.demo@smartretail.local",
        "customer_id": "12347",
        "country": "Iceland",
        "address": "1 Aurora Street, Reykjavik",
    },
    {
        "email": "regular.demo@smartretail.local",
        "customer_id": "12349",
        "country": "Italy",
        "address": "12 Via Torino, Milan",
    },
    {
        "email": "risk.demo@smartretail.local",
        "customer_id": "12346",
        "country": "United Kingdom",
        "address": "18 Regent Road, London",
    },
]


def _top_demo_products(db: Session, needed: int = 6) -> list[Product]:
    products = db.execute(
        select(Product).order_by(Product.is_best_seller.desc(), Product.review_count.desc(), Product.name.asc()).limit(needed)
    ).scalars().all()
    if len(products) < needed:
        raise ValueError(f"Seed the catalog with at least {needed} products before creating demo scenarios.")
    return products


def _delete_demo_data(db: Session, emails: Sequence[str]) -> None:
    users = db.execute(select(UserAccount).where(UserAccount.email.in_(list(emails)))).scalars().all()
    user_ids = [user.id for user in users]

    orders = []
    if user_ids or emails:
        query = select(Order)
        if emails:
            query = query.where(Order.email.in_(list(emails)))
        orders = db.execute(query).scalars().all()
    order_ids = [order.id for order in orders]

    if order_ids:
        db.execute(delete(OrderItem).where(OrderItem.order_id.in_(order_ids)))
        db.execute(delete(Order).where(Order.id.in_(order_ids)))
    if user_ids:
        db.execute(delete(UserAccount).where(UserAccount.id.in_(user_ids)))
    db.commit()


def seed_demo_scenarios(db: Session, *, reset_existing: bool = True) -> dict:
    emails = [account["email"] for account in DEMO_ACCOUNTS]
    if reset_existing:
        _delete_demo_data(db, emails)

    products = _top_demo_products(db)
    bundles = [
        [{"stock_code": products[0].stock_code, "quantity": 1}, {"stock_code": products[1].stock_code, "quantity": 1}],
        [{"stock_code": products[2].stock_code, "quantity": 1}, {"stock_code": products[3].stock_code, "quantity": 2}],
        [{"stock_code": products[4].stock_code, "quantity": 1}, {"stock_code": products[5].stock_code, "quantity": 1}],
    ]

    accounts = []
    order_numbers = []
    for config, items in zip(DEMO_ACCOUNTS, bundles, strict=False):
        account = upsert_demo_account(
            db,
            email=config["email"],
            country=config["country"],
            address=config["address"],
            customer_id=config["customer_id"],
        )
        profile = build_customer_profile(account)
        order = create_order(
            db,
            email=config["email"],
            country=config["country"],
            address=config["address"],
            payment_method="demo_card",
            customer_id=config["customer_id"],
            items=items,
        )
        order_numbers.append(order.order_number)
        accounts.append(
            {
                "email": config["email"],
                "customer_id": config["customer_id"],
                "country": config["country"],
                "segment": profile["segment"]["name"],
                "churn_label": profile["churn"]["label"],
            }
        )

    notes = [
        "Demo accounts are linked to historical CustomerID values so segment and churn views are populated.",
        "Demo orders use the current top products in the seeded catalog.",
        "Use /api/v1/admin/orders/summary after seeding to verify the admin dashboard state.",
    ]
    return {
        "accounts": accounts,
        "order_numbers": order_numbers,
        "notes": notes,
    }


def build_demo_runbook() -> dict:
    return {
        "checklist": [
            "Bootstrap the app database and catalog before the demo.",
            "Seed the demo scenarios so admin orders, profile data, and churn examples are ready.",
            "Use the seeded customer IDs 12347, 12349, and 12346 for VIP, regular, and at-risk walkthroughs.",
            "If the schema changed, recreate backend/app_data/smartretail.db before rerunning bootstrap.",
        ],
        "steps": [
            {
                "step": 1,
                "title": "Bootstrap system",
                "endpoint": "/api/v1/admin/bootstrap",
                "method": "POST",
                "purpose": "Create tables, seed catalog, and register model artifacts.",
            },
            {
                "step": 2,
                "title": "Seed demo accounts and orders",
                "endpoint": "/api/v1/admin/demo/seed",
                "method": "POST",
                "purpose": "Create repeatable storefront and admin demo data.",
            },
            {
                "step": 3,
                "title": "Verify admin summary",
                "endpoint": "/api/v1/admin/orders/summary",
                "method": "GET",
                "purpose": "Confirm orders exist by status, country, and segment.",
            },
            {
                "step": 4,
                "title": "Verify storefront journey",
                "endpoint": "/api/v1/cart/summary and /api/v1/checkout",
                "method": "POST",
                "purpose": "Confirm product pricing and checkout still work after seeding.",
            },
            {
                "step": 5,
                "title": "Verify analytics and Customer 360",
                "endpoint": "/api/v1/analytics/dashboard and /api/v1/customers/360/{customer_id}",
                "method": "GET",
                "purpose": "Confirm analytics and customer intelligence pages resolve with live demo data.",
            },
        ],
    }
