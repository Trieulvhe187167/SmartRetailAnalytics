from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.user_account import UserAccount
from app.schemas.account import AccountRead, AccountUpsertRequest, CustomerProfileRead
from app.services.customer_profile import build_customer_profile, upsert_demo_account

router = APIRouter()


@router.post("/accounts/demo-login", response_model=CustomerProfileRead)
def demo_login(payload: AccountUpsertRequest, db: Session = Depends(get_db)) -> CustomerProfileRead:
    account = upsert_demo_account(
        db,
        email=str(payload.email),
        country=payload.country,
        address=payload.address,
        customer_id=payload.customer_id,
    )
    return CustomerProfileRead(**build_customer_profile(account))


@router.get("/accounts/profile", response_model=CustomerProfileRead)
def get_account_profile(email: str = Query(...), db: Session = Depends(get_db)) -> CustomerProfileRead:
    account = db.execute(select(UserAccount).where(UserAccount.email == email)).scalar_one_or_none()
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found.")
    return CustomerProfileRead(**build_customer_profile(account))


@router.get("/accounts", response_model=list[AccountRead])
def list_accounts(db: Session = Depends(get_db)) -> list[AccountRead]:
    accounts = db.execute(select(UserAccount).order_by(UserAccount.created_at.desc())).scalars().all()
    return [AccountRead.model_validate(account) for account in accounts]
