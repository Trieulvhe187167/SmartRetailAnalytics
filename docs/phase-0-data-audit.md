# Phase 0 - Data Audit And Integration Contract

## 1. Muc tieu

Phase 0 chot 3 viec truoc khi dung website:

1. Kiem ke cac data asset hien co tu notebooks/output.
2. Map tung man hinh trong website vao dung data source.
3. Chot application data contract va ghi nhan rui ro tich hop.

## 2. Data Asset Inventory

### 2.1 Nguon du lieu goc va du lieu da clean

| File | Vai tro | Ghi chu |
| --- | --- | --- |
| `data_raw/Online_Retail.xlsx` | Raw dataset | Dau vao goc cho pipeline |
| `data_clean/clean_transactions.csv` | Giao dich da clean | Co `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`, `LineTotal` |
| `data_clean/basket_by_invoice.csv` | Gio hang theo hoa don | Dau vao cho association rules |
| `data_clean/rfm_features.csv` | RFM mo rong theo khach | Dau vao segmentation |
| `data_clean/customer_model_data.csv` | Feature + nhan churn | Dau vao predictive modeling |

### 2.2 Output cho recommendation va analytics

| File | Vai tro | Ghi chu |
| --- | --- | --- |
| `output_rules/rules_global.csv` | Luat mua kem global | Dung cho `Frequently bought together`, `Customers also bought` |
| `output_rules/rules_by_country/*.csv` | Luat theo quoc gia | Hien co 7 nuoc: Belgium, EIRE, France, Germany, Netherlands, Spain, United Kingdom |
| `output_rules/top20_rules_business.csv` | Top rule cho business | Phu hop dashboard/admin |
| `output_segmentation/customers_with_cluster.csv` | Gan cluster tung customer | Dung cho profile, Customer 360, segment badge |
| `output_segmentation/cluster_profile.csv` | So lieu chi tiet theo cluster | Dung cho trang segment detail |
| `output_segmentation/cluster_summary_named.csv` | Tom tat 4 cum | Dung cho dashboard/segment cards |
| `output_segmentation/marketing_actions.csv` | Goi y hanh dong marketing | Dung cho segment pages |
| `output_segmentation/top_products_by_cluster.csv` | San pham noi bat theo cum | Dung cho recommendation theo segment |
| `output_segmentation/top_products_by_country_cluster.csv` | San pham theo country + cluster | Dung cho recommendation fallback |
| `output_modeling/best_model.pkl` | Artifact model churn | Pipeline sklearn da train |
| `output_modeling/model_metrics.csv` | Chi so model | Dung cho admin/model page |
| `output_modeling/business_insights.csv` | Insight mo hinh | Dung cho churn/admin |
| `output_modeling/churn_predictions_test.csv` | Mau output predict | Dung de doi chieu schema |
| `output_modeling/demo_customer_context.csv` | Customer context demo | Minh hoa input cho recommendation |
| `output_modeling/demo_recommendation_sample.csv` | Mau recommendation hop nhat | Minh hoa output engine |

### 2.3 Hien trang tong quan

- `clean_transactions.csv`: 397884 dong giao dich
- `clean_transactions.csv`: 3665 `StockCode` duy nhat
- `clean_transactions.csv`: 4338 `CustomerID` duy nhat
- `clean_transactions.csv`: 37 quoc gia
- Rules theo country hien chi co 7 quoc gia, do do phai co fallback ve global rules
- Segmentation dang co san `K = 4`
- Churn model artifact da co, nhung label hien tai la label quy uoc tu `Recency`

## 3. Mapping Du Lieu Theo Man Hinh

### 3.1 Storefront

| Man hinh | Data source chinh | Data can tao them trong app |
| --- | --- | --- |
| Home | `clean_transactions.csv`, `rules_global.csv`, `top_products_by_country_cluster.csv` | CMS/banner, featured collection, product images |
| Products | `clean_transactions.csv` | Product catalog chuan hoa, rating gia lap, best-seller flag |
| Product Detail | `clean_transactions.csv`, `rules_global.csv`, `rules_by_country/*.csv` | Product media, long description |
| Cart | `rules_global.csv`, `rules_by_country/*.csv`, `top_products_by_cluster.csv`, `top_products_by_country_cluster.csv` | Cart state, pricing summary, shipping fee rules |
| Checkout | Khong co trong notebook outputs | Order table, shipping info, payment demo, tax/shipping demo |
| Order Success / Order History | Khong co trong notebook outputs | Order persistence trong app DB |
| Account / Profile | `customers_with_cluster.csv`, `customer_model_data.csv` | Auth demo, dia chi, mapping email -> CustomerID |

### 3.2 AI / Analytics

| Man hinh | Data source chinh | Ghi chu |
| --- | --- | --- |
| Insights Dashboard | `clean_transactions.csv`, `cluster_summary_named.csv` | KPI revenue/orders/customers/top countries tinh tu transactions |
| Country Insights | `clean_transactions.csv`, `rules_by_country/*.csv`, `top_products_by_country_cluster.csv` | Can fallback neu nuoc khong co file rules rieng |
| Customer Segments | `cluster_summary_named.csv`, `cluster_profile.csv`, `marketing_actions.csv`, `top_products_by_cluster.csv` | Trang trung tam cho segmentation |
| Basket Rules Explorer | `rules_global.csv`, `rules_by_country/*.csv` | Can parse `antecedents` / `consequents` thanh arrays |
| Churn Prediction | `best_model.pkl`, `customer_model_data.csv`, `business_insights.csv` | Input theo `CustomerID` hoac feature form |
| Customer 360 | `customers_with_cluster.csv`, `clean_transactions.csv`, `customer_model_data.csv`, `rules_global.csv`, `rules_by_country/*.csv`, `top_products_by_country_cluster.csv` | Trang tong hop khach hang |

### 3.3 Admin

| Man hinh | Data source chinh | Data can tao them trong app |
| --- | --- | --- |
| Product Management | `clean_transactions.csv` | Product master table de CRUD |
| Orders Management | Khong co trong notebook outputs | Order table + order status history |
| Data / Model Management | Toan bo `data_raw`, `data_clean`, `output_rules`, `output_segmentation`, `output_modeling` | Job logs, model registry, pipeline runs |

## 4. Canonical Application Data Contract

Day la contract de backend/frontend dung chung. Khong bat buoc trung 1:1 voi CSV.

### 4.1 Product

```json
{
  "id": "string",
  "stockCode": "string",
  "name": "string",
  "description": "string",
  "unitPrice": 0,
  "imageUrl": "string | null",
  "rating": 0,
  "reviewCount": 0,
  "isBestSeller": true,
  "countriesAvailable": ["string"],
  "source": "derived_from_transactions"
}
```

Nguon sinh:

- `stockCode`: `StockCode`
- `name` / `description`: `Description`
- `unitPrice`: lay median hoac latest `UnitPrice` theo `StockCode`
- `isBestSeller`: derive tu revenue/quantity
- `countriesAvailable`: cac `Country` da tung mua ma hang do

Thieu hien tai:

- `imageUrl`
- `rating`, `reviewCount`
- `inventory`

### 4.2 Customer Profile

```json
{
  "customerId": "string",
  "email": "string | null",
  "country": "string",
  "address": "string | null",
  "rfm": {
    "recency": 0,
    "frequency": 0,
    "monetary": 0,
    "avgOrderValue": 0,
    "avgBasketSize": 0
  },
  "segment": {
    "id": 0,
    "name": "string"
  },
  "churn": {
    "score": 0,
    "label": "Low | Medium | High"
  }
}
```

Nguon sinh:

- `rfm`: `customer_model_data.csv` hoac `customers_with_cluster.csv`
- `segment`: `customers_with_cluster.csv`
- `churn.score`: predict tu `best_model.pkl`

Thieu hien tai:

- `email`
- `address`
- mapping account dang nhap demo -> `CustomerID`

### 4.3 Order

```json
{
  "orderId": "string",
  "customerId": "string | null",
  "email": "string",
  "country": "string",
  "status": "pending | paid | shipping | done",
  "items": [
    {
      "productId": "string",
      "stockCode": "string",
      "name": "string",
      "unitPrice": 0,
      "quantity": 0,
      "lineTotal": 0
    }
  ],
  "subtotal": 0,
  "shippingFee": 0,
  "grandTotal": 0,
  "createdAt": "datetime"
}
```

Trang thai va persistence cho `Order` khong ton tai trong notebooks, bat buoc phai co app database rieng tu Phase 1.

### 4.4 Basket Rule

```json
{
  "scope": "global | country",
  "country": "string | null",
  "antecedents": ["string"],
  "consequents": ["string"],
  "antecedentDescriptions": ["string"],
  "consequentDescriptions": ["string"],
  "support": 0,
  "confidence": 0,
  "lift": 0,
  "businessExplanation": "string"
}
```

Nguon sinh:

- `rules_global.csv`
- `rules_by_country/*.csv`

Luu y:

- CSV hien dang luu `antecedents`, `consequents` dang chuoi phan tach bang `|`
- Backend nen parse san ve mang de UI co the filter/search de hon

### 4.5 Segment Summary

```json
{
  "clusterId": 0,
  "clusterName": "string",
  "customerCount": 0,
  "customerPct": 0,
  "meanRecency": 0,
  "meanFrequency": 0,
  "meanMonetary": 0,
  "meanAvgOrderValue": 0,
  "meanAvgBasketSize": 0,
  "topProducts": [],
  "suggestedAction": "string"
}
```

Nguon sinh:

- `cluster_profile.csv`
- `top_products_by_cluster.csv`
- `marketing_actions.csv`

### 4.6 Churn Prediction Result

```json
{
  "customerId": "string",
  "probability": 0,
  "label": "Low | Medium | High",
  "topFactors": [
    {
      "feature": "string",
      "impact": "positive | negative",
      "magnitude": 0
    }
  ],
  "recommendedAction": "string"
}
```

Nguon sinh:

- Probability: `best_model.pkl`
- Insight text: `business_insights.csv`
- Recommended action: quy tac app-level dua tren label + segment

## 5. Khoang Trong Du Lieu Can Buoc App Bo Sung

### 5.1 Bat buoc cho storefront

- Product images
- Rating / review gia lap
- Inventory / stock status demo
- User accounts va auth demo
- Shipping address
- Order persistence
- Payment method demo

### 5.2 Bat buoc cho admin

- Pipeline run logs
- Model/rule version metadata
- File upload records
- Download history neu can demo

### 5.3 Bat buoc cho recommendation runtime

- Cart state theo session/user
- Resolver map `StockCode` <-> product master record
- Fallback chain:
  1. country rule
  2. global rule
  3. top products by country + cluster
  4. top products by cluster

## 6. Rui Ro Va Van De Can Chot

### 6.1 Rui ro nghiem trong

1. Churn leakage
   - README da ghi ro label churn hien duoc tao tu `Recency > 90`.
   - Neu model van dung `Recency` lam feature thi metric co the dep gia.
   - `model_metrics.csv` dang cho ket qua 1.0 tren nhieu model, day la dau hieu canh bao manh.
   - Ket luan: churn page chi nen demo hoc may, khong duoc trinh bay nhu mo hinh production-ready.

2. Khong co order/account data thuc cho luong storefront
   - Notebook outputs khong chua bang don hang cua web app.
   - Mọi flow checkout, order history, order status phai duoc dung trong app database.

3. Product catalog chua ton tai o dang master data
   - Hien chi co giao dich theo `StockCode` trong transactions.
   - Can tao bang `products` duoc suy ra tu transactions va bo sung metadata demo.

### 6.2 Rui ro trung binh

1. Coverage rules theo country chua day du
   - Chi co 7 quoc gia co file rules rieng.
   - Nhieu man hinh co country filter nen can fallback global.

2. Kieu du lieu trong CSV chua toi uu cho API
   - `Items` trong `basket_by_invoice.csv` dang la chuoi list.
   - `antecedents` / `consequents` dang la chuoi co dau `|`.
   - Can normalize truoc khi expose len frontend.

3. Khach moi khong co `CustomerID`
   - Segmentation va churn hien phu thuoc `CustomerID`.
   - Guest checkout / account moi se khong co segment chuan tu dataset lich su.

### 6.3 Rui ro nho

1. Typo notebook segmentation
   - `cluster_od` can doi thanh `cluster_id` neu chay lai export.

2. Image/rating chi la du lieu demo
   - Can danh dau la mock data, tranh nham la business data that.

## 7. Quyet Dinh Chot Sau Phase 0

1. Website MVP se dung mo hinh hybrid:
   - Analytics pages doc tu output CSV/model co san
   - Storefront va admin van hanh tren app database rieng

2. Product catalog se duoc seed tu `clean_transactions.csv`
   - Gom theo `StockCode`
   - Gia dung median `UnitPrice`
   - Ten/mac dinh dung `Description`

3. Recommendation engine se khong doc truc tiep CSV o frontend
   - Backend se load va normalize rules/segment outputs
   - Frontend chi dung contract da chot

4. Churn page se gan nhan `demo prediction`
   - Co note ro rang ve label quy uoc va leakage risk

## 8. Exit Criteria Cho Phase 0

Phase 0 duoc xem la xong khi:

- Da chot data source cho tung man hinh
- Da chot canonical contract cho `Product`, `Customer`, `Order`, `BasketRule`, `SegmentSummary`, `ChurnPredictionResult`
- Da liet ke khoang trong du lieu can app bo sung
- Da ghi nhan va chap nhan rui ro churn leakage + country rule fallback

## 9. Dau Vao Cho Phase 1

Phase 1 nen bat dau voi cac task sau:

1. Chon stack frontend/backend/database.
2. Tao product seed script tu `clean_transactions.csv`.
3. Tao app tables: `products`, `users`, `orders`, `order_items`, `pipeline_runs`, `model_registry`.
4. Tao service layer:
   - product catalog service
   - recommendation service
   - analytics query service
   - churn inference service
5. Tao API contracts theo dung schema o Muc 4.
