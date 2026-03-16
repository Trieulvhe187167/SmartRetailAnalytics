from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.customer360 import Customer360Response
from app.services.customer360 import get_customer_360

router = APIRouter()


@router.get("/customers/360/{customer_id}", response_model=Customer360Response)
def customer_360(customer_id: str, recent_limit: int = Query(default=5, ge=1, le=20), db: Session = Depends(get_db)) -> Customer360Response:
    result = get_customer_360(db, customer_id=customer_id, recent_limit=recent_limit)
    if result is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return Customer360Response(**result)
