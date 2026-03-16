from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.churn import ChurnPredictionRequest, ChurnPredictionResponse
from app.services.churn import predict_churn

router = APIRouter()


@router.post("/churn/predict", response_model=ChurnPredictionResponse)
def churn_predict(payload: ChurnPredictionRequest) -> ChurnPredictionResponse:
    try:
        result = predict_churn(
            customer_id=payload.customer_id,
            features=payload.features.model_dump() if payload.features else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ChurnPredictionResponse(**result)
