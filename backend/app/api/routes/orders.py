from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.order import CartSummaryRead, CartSummaryRequest, CheckoutRequest, CheckoutResponse, OrderListResponse, OrderRead
from app.services.checkout import build_cart_summary, create_order, get_order_by_number, list_orders

router = APIRouter()


@router.post("/cart/summary", response_model=CartSummaryRead)
def get_cart_summary(payload: CartSummaryRequest, db: Session = Depends(get_db)) -> CartSummaryRead:
    try:
        summary = build_cart_summary(db, items=[item.model_dump() for item in payload.items], country=payload.country)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return CartSummaryRead(**summary)


@router.post("/checkout", response_model=CheckoutResponse)
def checkout(payload: CheckoutRequest, db: Session = Depends(get_db)) -> CheckoutResponse:
    try:
        order = create_order(
            db,
            email=str(payload.email),
            country=payload.country,
            address=payload.address,
            payment_method=payload.payment_method,
            customer_id=payload.customer_id,
            items=[item.model_dump() for item in payload.items],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    order_data = get_order_by_number(db, order.order_number)
    return CheckoutResponse(order=OrderRead(**order_data), message="Order created successfully.")


@router.get("/orders", response_model=OrderListResponse)
def get_orders(
    email: str | None = Query(default=None),
    customer_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> OrderListResponse:
    orders = list_orders(db, email=email, customer_id=customer_id)
    return OrderListResponse(items=[OrderRead(**order) for order in orders], total=len(orders))


@router.get("/orders/{order_number}", response_model=OrderRead)
def get_order(order_number: str, db: Session = Depends(get_db)) -> OrderRead:
    order = get_order_by_number(db, order_number)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    return OrderRead(**order)
