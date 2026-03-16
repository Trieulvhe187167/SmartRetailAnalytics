# Phase 2 - Bootstrap, Registry, And Catalog Enrichment

## 1. Goals

Phase 2 hoan thien lop van hanh de Phase 3 co the dung storefront va admin tren mot nen du lieu on dinh.

## 2. Delivered In This Phase

- app bootstrap service cho admin runtime
- pipeline run logging cho qua trinh bootstrap
- model registry bootstrap tu artifact va metrics hien co
- catalog image placeholder mapping theo `StockCode`
- admin endpoints de bootstrap va sync metadata

## 3. Bootstrap Flow

`POST /api/v1/admin/bootstrap` hoac script `python -m scripts.bootstrap_app` se thuc hien:

1. tao `pipeline_runs` record voi status `running`
2. seed hoac reseed bang `products` tu `clean_transactions.csv`
3. sync `model_registry` tu `best_model.pkl` va `model_metrics.csv`
4. cap nhat `pipeline_runs` sang `completed` hoac `failed`

## 4. Product Image Strategy

Catalog van chua co anh that. Phase 2 dung placeholder SVG runtime:

- `image_url` cua moi product tro den `GET /api/v1/products/{stock_code}/image`
- API se render SVG dua tren `StockCode` va ten san pham
- cach nay giu contract `image_url` hop le ma khong can asset thu cong

## 5. New Endpoints

- `POST /api/v1/admin/bootstrap`
- `POST /api/v1/admin/model-registry/bootstrap`
- `GET /api/v1/products/{stock_code}/image`

## 6. What This Enables Next

Sau phase nay, co the bat dau:

- cart and checkout persistence
- admin data/model page voi log that
- frontend ProductCard co anh placeholder on dinh
- bootstrap local environment chi bang 1 lenh

## 7. Remaining Gaps

- chua co migration framework
- chua co order/cart business logic
- chua co pipeline executor cho notebooks
- chua co recommendation runtime
- chua co churn inference endpoint
