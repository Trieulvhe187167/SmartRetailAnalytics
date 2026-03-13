# README - demo_recommendation.ipynb

## Mục đích
Notebook này demo pipeline recommendation bằng cách ghép segmentation và association rules.

## Đầu vào
### Bắt buộc
- `output_segmentation/customers_with_cluster.csv`
- `output_rules/rules_global.csv`

### Tùy chọn
- `output_segmentation/top_products_by_cluster.csv`
- `output_segmentation/top_products_by_country_cluster.csv`
- `output_rules/rules_by_country/*.csv`

## Xử lý chính
- Lấy `Country`, `Cluster`, `ClusterName` theo `CustomerID`
- Gợi ý top sản phẩm theo `Country + Cluster`
- Nếu giỏ hàng có item A thì tìm rule `A -> B`
- Fallback từ rules theo country về rules global nếu cần
- Gộp nhiều nguồn recommendation thành bảng cuối

## Đầu ra
- `output_modeling/demo_customer_context.csv`
- `output_modeling/demo_recommendation_sample.csv`

## Ý nghĩa
Đây là notebook minh họa flow recommendation đúng tinh thần đề tài, không phải hệ thống production hoàn chỉnh.
