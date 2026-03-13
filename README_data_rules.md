# Data Rules

## Data Dictionary
- `InvoiceNo`: mã hóa đơn
- `StockCode`: mã sản phẩm
- `Description`: mô tả sản phẩm
- `Quantity`: số lượng
- `InvoiceDate`: thời gian giao dịch
- `UnitPrice`: đơn giá
- `CustomerID`: mã khách hàng
- `Country`: quốc gia
- `LineTotal`: doanh thu dòng giao dịch

## Cleaning Rules
- Loại hóa đơn hủy (`InvoiceNo` bắt đầu bằng `C`)
- Giữ `Quantity > 0` và `UnitPrice > 0`
- Loại dòng thiếu `CustomerID`
- Parse `InvoiceDate` bằng `pd.to_datetime`
- Winsorize `LineTotal` theo percentile 0.1% và 99.9%

## Output Files
- `clean_transactions.csv`
- `basket_by_invoice.csv`
- `rfm_features.csv`
- `customer_model_data.csv`

## Ghi chú
- Nếu support đặt quá cao thì số luật sinh ra sẽ ít.
- Với các quốc gia nhỏ, dữ liệu có thể không đủ để tạo rule mạnh.
- Label churn hiện tại là label quy ước, không phải nhãn thực tế từ hệ thống CRM.
