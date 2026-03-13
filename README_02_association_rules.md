# README - 02_association_rules.ipynb

## Mục đích
Notebook này khai phá association rules từ dữ liệu giỏ hàng theo hóa đơn để tìm cơ hội cross-sell và bundle.

## Đầu vào
- `data_clean/basket_by_invoice.csv`
- `data_clean/clean_transactions.csv`

## Xử lý chính
- Chuyển cột `Items` từ chuỗi sang list
- One-hot encode transaction bằng `TransactionEncoder`
- Tìm frequent itemsets bằng `FP-Growth`
- Sinh association rules theo `lift`
- Lọc các luật mạnh theo `confidence`, `lift`, `support`
- Xuất rules global, rules theo country và bảng top rules cho business

## Đầu ra
- `output_rules/rules_global.csv`
- `output_rules/rules_by_country/*.csv`
- `output_rules/top20_rules_business.csv`

## Ý nghĩa
- Hỗ trợ gợi ý mua kèm
- Hỗ trợ merchandising và bundle
- Là đầu vào cho notebook demo recommendation
