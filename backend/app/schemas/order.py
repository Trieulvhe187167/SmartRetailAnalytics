from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field


class CartItemInput(BaseModel):
    stock_code: str
    quantity: int = Field(default=1, ge=1, le=99)


class CartSummaryRequest(BaseModel):
    country: str | None = None
    items: list[CartItemInput] = Field(min_length=1)


class CartLineRead(BaseModel):
    product_id: int | None
    stock_code: str
    name: str
    unit_price: Decimal
    quantity: int
    line_total: Decimal
    image_url: str | None


class CartSummaryRead(BaseModel):
    items: list[CartLineRead]
    subtotal: Decimal
    shipping_fee: Decimal
    grand_total: Decimal
    currency: str = "GBP"


class CheckoutRequest(BaseModel):
    email: EmailStr
    country: str
    address: str
    payment_method: str = "demo_card"
    customer_id: str | None = None
    items: list[CartItemInput] = Field(min_length=1)


class OrderLineRead(BaseModel):
    product_id: int | None
    stock_code: str
    name: str
    unit_price: Decimal
    quantity: int
    line_total: Decimal


class OrderRead(BaseModel):
    order_number: str
    customer_id: str | None
    email: EmailStr
    country: str
    shipping_address: str | None
    payment_method: str | None
    status: str
    subtotal: Decimal
    shipping_fee: Decimal
    grand_total: Decimal
    created_at: datetime | None
    items: list[OrderLineRead]


class CheckoutResponse(BaseModel):
    order: OrderRead
    message: str


class OrderListResponse(BaseModel):
    items: list[OrderRead]
    total: int
