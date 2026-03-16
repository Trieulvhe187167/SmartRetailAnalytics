# Phase 8 - Demo Readiness And QA Handoff

## 1. Goals

Phase 8 chot MVP o muc do co the demo lap lai duoc va co checklist QA ro rang.

## 2. Delivered In This Phase

- `POST /api/v1/admin/demo/seed`
- `GET /api/v1/admin/demo/runbook`
- smoke script: `backend/scripts/smoke_demo.ps1`
- demo and QA guide cho toan bo flow

## 3. Demo Seed

`POST /api/v1/admin/demo/seed` tao san:

- 3 demo accounts gan voi `CustomerID` lich su
- 3 demo orders dung top products trong catalog
- order numbers de mo lai trong admin hoac order history

Demo accounts hien tai:

- `vip.demo@smartretail.local` -> `CustomerID 12347`
- `regular.demo@smartretail.local` -> `CustomerID 12349`
- `risk.demo@smartretail.local` -> `CustomerID 12346`

## 4. Demo Runbook

`GET /api/v1/admin/demo/runbook` tra ve checklist va cac buoc API de trinh bay:

1. bootstrap system
2. seed demo data
3. verify admin orders summary
4. walk storefront flow
5. walk analytics and customer intelligence flow

## 5. Smoke Script

Script PowerShell `backend/scripts/smoke_demo.ps1` se kiem tra nhanh:

- health
- bootstrap
- demo seed
- admin orders summary
- analytics dashboard
- customer 360
- churn predict
- cart summary
- recommendation product

Script nay can server dang chay local truoc khi thuc hien.

## 6. QA Checklist

Truoc buoi demo, can xac nhan:

- catalog da duoc seed
- demo seed tao ra order trong admin summary
- analytics dashboard tra ve KPI khong rong
- country insights tra ve du lieu cho `United Kingdom`
- segment pages tra ve du 4 cluster
- churn predict tra ve `probability`, `label`, `warnings`
- customer 360 tra ve recent purchases va recommendation sections
- checkout tao them order moi thanh cong

## 7. Definition Of Done Status

Sau Phase 8, MVP backend da co:

- storefront core flow
- recommendation runtime
- analytics pages backend
- churn prediction va customer 360
- admin operations va demo seed flow
- tai lieu va smoke runbook de handoff cho frontend/demo

## 8. Remaining Risks

- chua co runtime verification trong environment hien tai vi thieu Python interpreter
- chua co frontend implementation
- churn model van mang leakage risk tu notebook goc
- chua co auth va permission that cho admin
