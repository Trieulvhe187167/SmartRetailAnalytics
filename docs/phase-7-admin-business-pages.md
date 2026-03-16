# Phase 7 - Admin Business Pages

## 1. Goals

Phase 7 hoan thien backend cho cac man hinh admin phuc vu demo van hanh:

- Product Management
- Orders Management
- order statistics theo country va segment

## 2. Delivered In This Phase

- `GET /api/v1/admin/products`
- `POST /api/v1/admin/products`
- `PATCH /api/v1/admin/products/{stock_code}`
- `DELETE /api/v1/admin/products/{stock_code}`
- `GET /api/v1/admin/orders`
- `PATCH /api/v1/admin/orders/{order_number}/status`
- `GET /api/v1/admin/orders/summary`

## 3. Product Management

Admin co the:

- xem danh sach product co search va pagination
- tao product thu cong cho demo
- sua metadata catalog
- xoa product

Khi xoa product, backend se clear `order_items.product_id` truoc de giu order history hop le.

## 4. Orders Management

Admin co the:

- filter orders theo `status`, `country`, `segment`
- xem order details da duoc serialize san
- cap nhat trang thai order

Segment trong order summary duoc resolve read-only tu `customers_with_cluster.csv` qua `customer_id`.
Neu order khong co `customer_id`, label se la `Guest / Unknown`.

## 5. Orders Summary

`GET /admin/orders/summary` tra ve:

- total orders
- total revenue
- status breakdown
- country breakdown
- segment breakdown

Day la du lieu de dung cho trang `Admin - Orders Management` va dashboard admin nho.

## 6. Constraints

- product CRUD hien la app-level master data, khong ghi nguoc vao CSV notebooks
- segment breakdown cua order phu thuoc vao mapping `customer_id` trong dataset lich su
- chua co role-based auth cho admin trong phase nay
