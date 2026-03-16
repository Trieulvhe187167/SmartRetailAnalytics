# Smart Retail Frontend

Role-based and guest-aware UI for the Smart Retail Analytics demo.

## What is included

- Public homepage for guest users with global best sellers, top countries, product listing, and global recommendation rules
- Login overlay with role selection for `Customer` and `Admin / Marketing / Sales`
- Customer storefront with homepage, product catalog, product detail, cart, checkout, order history, and profile
- Admin dashboard with KPIs, country insights, orders, product CRUD, segments, basket rules, churn, customer 360, and data/model operations
- Local Node proxy so the browser can call backend APIs without extra CORS setup

## Run locally

1. Start the backend API first on `http://127.0.0.1:8000`
2. Start the frontend server:

```powershell
cd D:\SmartRetailAnalytics\frontend
npm start
```

3. Open `http://127.0.0.1:4173`

## User flows

- Guest: opens the public homepage and can browse products, global best sellers, and global recommendation blocks.
- Customer: logs in from the overlay, enters the storefront homepage, sees country-aware and cart-aware recommendations, then can checkout.
- Admin: logs in from the overlay and enters the analytics and operations dashboard.

## Optional configuration

The static server proxies `/api/*` and `/health` to the backend origin. Change it if needed:

```powershell
$env:BACKEND_ORIGIN = "http://127.0.0.1:8001"
npm start
```

Change frontend port:

```powershell
$env:PORT = "4300"
npm start
```

## Notes

- The UI is dependency-free and does not require a bundler.
- If the backend is offline, the UI stays usable and shows clear empty or offline states.
- Catalog images use the backend placeholder SVG endpoint when no image URL exists.
