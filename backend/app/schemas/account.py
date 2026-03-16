from __future__ import annotations

from pydantic import BaseModel, ConfigDict, EmailStr


class SegmentBadge(BaseModel):
    id: int | None = None
    name: str | None = None


class ChurnBadge(BaseModel):
    score: float | None = None
    label: str | None = None


class CustomerRfm(BaseModel):
    recency: float | None = None
    frequency: float | None = None
    monetary: float | None = None
    avg_order_value: float | None = None
    avg_basket_size: float | None = None


class AccountUpsertRequest(BaseModel):
    email: EmailStr
    country: str | None = None
    address: str | None = None
    customer_id: str | None = None


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    customer_id: str | None
    country: str | None
    address: str | None


class CustomerProfileRead(BaseModel):
    account: AccountRead
    rfm: CustomerRfm
    segment: SegmentBadge
    churn: ChurnBadge
