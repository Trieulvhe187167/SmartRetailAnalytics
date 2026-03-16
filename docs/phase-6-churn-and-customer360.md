# Phase 6 - Churn Prediction And Customer 360

## 1. Goals

Phase 6 bo sung 2 man hinh tri tue cap customer:

- Churn Prediction
- Customer 360

## 2. Delivered In This Phase

- `POST /api/v1/churn/predict`
- `GET /api/v1/customers/360/{customer_id}`

## 3. Churn Prediction Behavior

Endpoint churn nhan mot trong hai kieu input:

1. `customer_id` de load feature tu `customer_model_data.csv`
2. `features` de predict truc tiep tu form input

Neu load duoc `best_model.pkl`, backend dung artifact de lay probability.
Neu khong load duoc model hoac inference that bai, backend fallback ve heuristic score.

## 4. Churn Safety Notes

Response churn luon kem warning ve leakage risk, vi nhan churn hien tai duoc tao tu `Recency` trong notebook goc.
Top factors va action recommendation duoc sinh theo heuristic business de giu demo on dinh va de giai thich.

## 5. Customer 360 Payload

Customer 360 tra ve:

- profile RFM
- segment hien tai
- churn prediction
- recent purchases tong hop theo invoice
- recommendation sections gom:
  - tu lich su mua gan day
  - tu segment
  - tu top products theo country

## 6. Constraints

- artifact model phu thuoc vao sklearn/joblib/pandas trong runtime
- top factors chua phai model explanation that su nhu SHAP
- Customer 360 hien dang dung lich su mua tu CSV notebook, khong phai order web app moi tao
