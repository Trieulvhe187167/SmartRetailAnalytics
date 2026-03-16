# Phase 5 - Analytics Pages Backend

## 1. Goals

Phase 5 bo sung backend cho cac man hinh analytics trong de tai:

- Insights Dashboard
- Country Insights
- Customer Segments
- Basket Rules Explorer

## 2. Delivered In This Phase

- `GET /api/v1/analytics/countries`
- `GET /api/v1/analytics/dashboard`
- `GET /api/v1/analytics/country-insights`
- `GET /api/v1/analytics/segments`
- `GET /api/v1/analytics/segments/{cluster_id}`
- `GET /api/v1/analytics/basket-rules`

## 3. Data Sources

Analytics layer doc tu cac file output co san:

- `data_clean/clean_transactions.csv`
- `output_segmentation/cluster_summary_named.csv`
- `output_segmentation/cluster_profile.csv`
- `output_segmentation/customers_with_cluster.csv`
- `output_segmentation/top_products_by_cluster.csv`
- `output_rules/rules_global.csv`
- `output_rules/rules_by_country/*.csv`

## 4. Dashboard Payload

Dashboard tra ve:

- KPI revenue / orders / customers
- top countries
- revenue by country
- top products overall
- segment distribution
- filter echo cho `country`, `date_from`, `date_to`

## 5. Country Insights Payload

Country insights tra ve:

- top products theo revenue
- top bundles / rules cua nuoc do
- segment distribution cua nuoc do
- text marketing recommendation duoc tong hop tu top product + top segment + top bundle

## 6. Segments Payload

- `/analytics/segments`: overview cua 4 cluster
- `/analytics/segments/{cluster_id}`: chi tiet cluster, top products va country presence

## 7. Basket Rules Explorer

`/analytics/basket-rules` cho phep chon `stock_code` A va loc theo:

- `country`
- `min_confidence`
- `min_lift`
- `limit`

Ket qua tra ve cac rule co A nam trong antecedent, phu hop cho trang explorer va nut `Add bundle to cart` o frontend.

## 8. Constraints

- dashboard filter date hien dang query truc tiep tren CSV runtime, chua co pre-aggregation
- country-specific rules chi co cho mot so thi truong, nen endpoint se fallback global khi can
- marketing recommendation la text tong hop theo heuristic, khong phai output tu model rieng
