# Phase 3 - Storefront Core Flow

## 1. Goals

Phase 3 hoan thien backend cho flow MVP cua storefront:

- account demo
- cart summary
- checkout tao order
- order history

## 2. Delivered In This Phase

- `POST /api/v1/accounts/demo-login`
- `GET /api/v1/accounts/profile`
- `POST /api/v1/cart/summary`
- `POST /api/v1/checkout`
- `GET /api/v1/orders`
- `GET /api/v1/orders/{order_number}`

## 3. Design Choices

### 3.1 Cart la request-driven

Khong tao bang `carts` trong phase nay.
Frontend co the giu state gio hang, sau do goi `POST /cart/summary` de tinh tong tien va `POST /checkout` de tao order.

### 3.2 Account la demo profile

`demo-login` upsert theo `email`, co the gan `customer_id` neu muon noi voi du lieu lich su.
Neu co `customer_id`, backend se bo sung:

- RFM
- Segment
- Churn badge demo

### 3.3 Checkout tao order that

Checkout luu vao bang:

- `orders`
- `order_items`
- `users` duoc update dia chi/quoc gia neu can

## 4. Demo Shipping Rule

- free ship neu subtotal >= 150 GBP
- UK: 6.99 GBP
- cac nuoc khac: 14.99 GBP

## 5. Churn Badge Trong Account

Phase nay chua goi model `.pkl`.
Profile account dung heuristic demo dua tren `Recency` va cot `churn` trong `customer_model_data.csv`.
Dieu nay du cho storefront badge, trong khi trang churn prediction se duoc lam rieng o phase sau.

## 6. Impact Cho Phase 4

Sau phase nay, frontend co the di tron flow:

1. login demo hoac guest
2. xem products
3. tinh cart summary
4. checkout tao order
5. mo order history
