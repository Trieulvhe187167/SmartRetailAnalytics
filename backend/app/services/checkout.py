from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.services.customer_profile import upsert_demo_account

MONEY = Decimal("0.01")


def _money(value: Decimal | int | float | str) -> Decimal:
    return Decimal(str(value)).quantize(MONEY, rounding=ROUND_HALF_UP)


def _shipping_fee(subtotal: Decimal, country: str | None) -> Decimal:
    if subtotal >= Decimal("150.00"):
        return Decimal("0.00")
    if (country or "").strip().lower() == "united kingdom":
        return Decimal("6.99")
    return Decimal("14.99")


def _build_order_number() -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return f"SRA-{timestamp}-{uuid4().hex[:6].upper()}"


def build_cart_summary(db: Session, items: list[dict], country: str | None = None) -> dict:
    if not items:
        return {
            "items": [],
            "subtotal": Decimal("0.00"),
            "shipping_fee": Decimal("0.00"),
            "grand_total": Decimal("0.00"),
            "currency": "GBP",
        }

    codes = [item["stock_code"] for item in items]
    products = {
        product.stock_code: product
        for product in db.execute(select(Product).where(Product.stock_code.in_(codes))).scalars().all()
    }

    missing_codes = [code for code in codes if code not in products]
    if missing_codes:
        raise ValueError(f"Unknown stock codes: {', '.join(sorted(set(missing_codes)))}")

    lines = []
    subtotal = Decimal("0.00")
    for item in items:
        product = products[item["stock_code"]]
        quantity = int(item["quantity"])
        line_total = _money(Decimal(product.unit_price) * quantity)
        subtotal += line_total
        lines.append(
            {
                "product_id": product.id,
                "stock_code": product.stock_code,
                "name": product.name,
                "unit_price": _money(product.unit_price),
                "quantity": quantity,
                "line_total": line_total,
                "image_url": product.image_url,
            }
        )

    shipping_fee = _shipping_fee(subtotal, country)
    grand_total = _money(subtotal + shipping_fee)
    return {
        "items": lines,
        "subtotal": _money(subtotal),
        "shipping_fee": shipping_fee,
        "grand_total": grand_total,
        "currency": "GBP",
    }


def create_order(
    db: Session,
    *,
    email: str,
    country: str,
    address: str,
    payment_method: str,
    customer_id: str | None,
    items: list[dict],
) -> Order:
    summary = build_cart_summary(db, items=items, country=country)
    account = upsert_demo_account(
        db,
        email=email,
        country=country,
        address=address,
        customer_id=customer_id,
    )

    order = Order(
        order_number=_build_order_number(),
        user_id=account.id,
        customer_id=account.customer_id,
        email=account.email,
        country=country,
        shipping_address=address,
        payment_method=payment_method,
        status="paid",
        subtotal=summary["subtotal"],
        shipping_fee=summary["shipping_fee"],
        grand_total=summary["grand_total"],
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    for line in summary["items"]:
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=line["product_id"],
                stock_code=line["stock_code"],
                name=line["name"],
                unit_price=line["unit_price"],
                quantity=line["quantity"],
                line_total=line["line_total"],
            )
        )
    db.commit()
    db.refresh(order)
    return order


def serialize_order(db: Session, order: Order) -> dict:
    items = db.execute(select(OrderItem).where(OrderItem.order_id == order.id).order_by(OrderItem.id.asc())).scalars().all()
    return {
        "order_number": order.order_number,
        "customer_id": order.customer_id,
        "email": order.email,
        "country": order.country,
        "shipping_address": order.shipping_address,
        "payment_method": order.payment_method,
        "status": order.status,
        "subtotal": _money(order.subtotal),
        "shipping_fee": _money(order.shipping_fee),
        "grand_total": _money(order.grand_total),
        "created_at": order.created_at,
        "items": [
            {
                "product_id": item.product_id,
                "stock_code": item.stock_code,
                "name": item.name,
                "unit_price": _money(item.unit_price),
                "quantity": item.quantity,
                "line_total": _money(item.line_total),
            }
            for item in items
        ],
    }


def list_orders(db: Session, email: str | None = None, customer_id: str | None = None) -> list[dict]:
    query = select(Order).order_by(Order.created_at.desc())
    if email:
        query = query.where(Order.email == email)
    if customer_id:
        query = query.where(Order.customer_id == customer_id)
    orders = db.execute(query).scalars().all()
    return [serialize_order(db, order) for order in orders]


def get_order_by_number(db: Session, order_number: str) -> dict | None:
    order = db.execute(select(Order).where(Order.order_number == order_number)).scalar_one_or_none()
    if order is None:
        return None
    return serialize_order(db, order)
