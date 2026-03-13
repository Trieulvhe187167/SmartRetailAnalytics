# README - 01_data_cleaning.ipynb

## Mục đích
Notebook này làm sạch dữ liệu giao dịch từ `Online_Retail.xlsx` và tạo các file đầu ra dùng cho những bước phân tích tiếp theo.

## Đầu vào
- `data_raw/Online_Retail.xlsx`

## Xử lý chính
- Chuẩn hóa tên cột
- Chuyển `InvoiceDate` sang kiểu thời gian
- Loại hóa đơn hủy (`InvoiceNo` bắt đầu bằng `C`)
- Giữ các dòng có `Quantity > 0` và `UnitPrice > 0`
- Loại dòng thiếu `CustomerID`
- Chuẩn hóa `Description`, `Country`
- Tạo `LineTotal = Quantity * UnitPrice`
- Winsorize `LineTotal` để giảm ảnh hưởng outlier

## Đầu ra
- `data_clean/clean_transactions.csv`
- `data_clean/basket_by_invoice.csv`
- `data_clean/rfm_features.csv`
- `data_clean/customer_model_data.csv`

## Vai trò trong dự án
- Cung cấp dữ liệu đầu vào cho association rules
- Cung cấp dữ liệu RFM cho segmentation
- Cung cấp dữ liệu churn cho predictive modeling

## Lưu ý
- Nếu chạy lại notebook từ đầu đến cuối, cần có `import os` trước phần export.
- Label `churn` hiện tại là nhãn quy ước dựa trên `Recency`, không phải nhãn thật từ hệ thống CRM.
