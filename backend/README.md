# Smart Retail Backend

Backend skeleton for the website MVP. It is designed to:

- seed a product catalog from `data_clean/clean_transactions.csv`
- keep storefront and admin runtime data in a local SQLite database
- expose API modules for products, analytics, recommendations, orders, and admin

## Suggested commands

Use any local Python 3.11 interpreter to create a virtual environment and install dependencies:

```powershell
cd D:\SmartRetailAnalytics\backend
<python-3.11-exe> -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

Bootstrap the app database and sync the catalog/model registry:

```powershell
.\.venv\Scripts\python.exe -m scripts.bootstrap_app --reset-catalog --reset-registry
```

Seed repeatable demo accounts and orders:

```powershell
Invoke-RestMethod -Method POST -Uri http://127.0.0.1:8000/api/v1/admin/demo/seed -ContentType application/json -Body '{"reset_existing":true}'
```

Run the smoke checklist after the server is up:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\smoke_demo.ps1
```

Initialize only the product catalog:

```powershell
.\.venv\Scripts\python.exe -m scripts.seed_products --reset
```

Start the API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API will expose:

- `GET /health`
- `GET /api/v1/products`
- `GET /api/v1/products/{stock_code}`
- `GET /api/v1/products/{stock_code}/image`
- `POST /api/v1/accounts/demo-login`
- `GET /api/v1/accounts/profile?email=...`
- `POST /api/v1/cart/summary`
- `POST /api/v1/checkout`
- `GET /api/v1/orders`
- `GET /api/v1/orders/{order_number}`
- `POST /api/v1/recommendations/product`
- `POST /api/v1/recommendations/cart`
- `GET /api/v1/analytics/countries`
- `GET /api/v1/analytics/dashboard`
- `GET /api/v1/analytics/country-insights`
- `GET /api/v1/analytics/segments`
- `GET /api/v1/analytics/segments/{cluster_id}`
- `GET /api/v1/analytics/basket-rules`
- `POST /api/v1/churn/predict`
- `GET /api/v1/customers/360/{customer_id}`
- `GET /api/v1/admin/products`
- `POST /api/v1/admin/products`
- `PATCH /api/v1/admin/products/{stock_code}`
- `DELETE /api/v1/admin/products/{stock_code}`
- `GET /api/v1/admin/orders`
- `PATCH /api/v1/admin/orders/{order_number}/status`
- `GET /api/v1/admin/orders/summary`
- `POST /api/v1/admin/demo/seed`
- `GET /api/v1/admin/demo/runbook`
- `GET /api/v1/analytics/data-sources`
- `GET /api/v1/admin/pipeline-runs`
- `GET /api/v1/admin/model-registry`
- `POST /api/v1/admin/catalog/seed`
- `POST /api/v1/admin/model-registry/bootstrap`
- `POST /api/v1/admin/bootstrap`

## Notes

- Analytics CSV files remain the system of record for insight pages.
- Orders, users, and pipeline metadata live in the app database.
- Churn prediction is demo-only because the original churn label has leakage risk.
- If you already created `backend/app_data/smartretail.db` before Phase 3, recreate it so the new order columns are applied.
