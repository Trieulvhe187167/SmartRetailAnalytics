# Phase 4 - Recommendation Runtime

## 1. Goals

Phase 4 dua recommendation logic tu notebook demo vao backend runtime de product page va cart co the goi truc tiep.

## 2. Delivered In This Phase

- loader cho `rules_global.csv`
- loader cho `rules_by_country/*.csv`
- loader cho `customers_with_cluster.csv`
- loader cho `top_products_by_cluster.csv`
- loader cho `top_products_by_country_cluster.csv`
- recommendation APIs cho product va cart

## 3. New Endpoints

- `POST /api/v1/recommendations/product`
- `POST /api/v1/recommendations/cart`

## 4. Fallback Logic

Backend ap dung thu tu sau:

1. country rule neu co `country` va co file rules cho nuoc do
2. global rule
3. top products theo `country + cluster`
4. top products theo `cluster`

## 5. Response Shape

Moi endpoint tra ve:

- `context`
- `sections[]`

Moi section co `title` va danh sach item da resolve sang product catalog neu ton tai. Neu product chua co trong catalog, backend van tra item toi thieu bang `stock_code` va description hint tu file analytics.

## 6. Product Page Mapping

`POST /recommendations/product` tra ve 2 block:

- `Customers also bought`
- `Best with this product`

## 7. Cart Page Mapping

`POST /recommendations/cart` tra ve 2 block:

- `Frequently bought together`
- `Recommended for your segment`

## 8. Constraints

- recommendation hien tai la read-only runtime, khong retrain model
- quality phu thuoc vao CSV outputs tu notebooks
- country-specific rules chi cover cac nuoc da co file trong `output_rules/rules_by_country`
- user khong co `customer_id` se chi nhan duoc rule-based recommendation, khong co segment fallback day du
