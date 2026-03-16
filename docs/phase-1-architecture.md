# Phase 1 - Application Architecture And Backend Skeleton

## 1. Stack Choice

Phase 1 chot stack nhu sau:

- Backend API: FastAPI
- ORM and local app database: SQLAlchemy + SQLite
- Runtime data split:
  - analytics data doc tu CSV/model outputs co san
  - transactional app data luu trong SQLite

Ly do:

- Repo da co san notebooks, CSV outputs, va model artifact Python.
- FastAPI phu hop de expose API cho storefront, admin, analytics.
- SQLite du cho MVP va demo end-to-end, khong tang do phuc tap van hanh.

## 2. Folder Structure

```text
backend/
  app/
    api/
    core/
    db/
    models/
    schemas/
    services/
    main.py
  scripts/
  app_data/
  pyproject.toml
```

## 3. Du Lieu O Phase 1

App database duoc tao de chua:

- `products`
- `users`
- `orders`
- `order_items`
- `pipeline_runs`
- `model_registry`

Trong phase nay, moi `products` da co seed service that su.

## 4. API Skeleton Da Chot

- `GET /health`
- `GET /api/v1/products`
- `GET /api/v1/products/{stock_code}`
- `GET /api/v1/analytics/data-sources`
- `GET /api/v1/admin/pipeline-runs`
- `GET /api/v1/admin/model-registry`
- `POST /api/v1/admin/catalog/seed`

## 5. Product Seeding Rule

Catalog duoc suy ra tu `data_clean/clean_transactions.csv`:

- group theo `StockCode`
- `name` va `description` lay tu `Description`
- `unit_price` = median `UnitPrice`
- `countries_available` = tap hop `Country`
- `review_count` = so order lines
- `is_best_seller` = top 10 percent theo revenue
- `rating` = gia lap, phan biet best-seller va non-best-seller

## 6. Gioi Han O Cuoi Phase 1

Chua co:

- auth flow
- cart va checkout services
- recommendation runtime
- churn inference runtime
- analytics queries chi tiet
- job runner cho pipeline

Nhung da co nen tang de build cac phase sau ma khong phai doi lai architecture.

## 7. Dau Vao Cho Phase 2

Phase 2 nen tap trung vao:

1. migration strategy va bootstrap script
2. catalog image mapping
3. order/cart services
4. pipeline run logging
5. model registry bootstrap tu output hien co
