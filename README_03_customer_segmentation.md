# README - 03_customer_segmentation.ipynb

## Mục đích
Notebook này phân cụm khách hàng dựa trên bộ RFM mở rộng để phục vụ báo cáo, marketing và recommendation demo.

## Đầu vào
- `data_clean/rfm_features.csv`
- `data_clean/clean_transactions.csv` (nếu cần phân tích sản phẩm)

## Xử lý chính
- Kiểm tra chất lượng dữ liệu RFM
- Trực quan hóa phân phối feature
- Log-transform các biến lệch phải
- Chuẩn hóa feature
- Chọn K bằng inertia và silhouette
- Chạy `K-Means` với `K = 4`
- So sánh nhanh với `DBSCAN`
- Gán tên business cho từng cluster
- Tạo top sản phẩm theo cluster và theo country-cluster

## Đầu ra
- `output_segmentation/customers_with_cluster.csv`
- `output_segmentation/cluster_profile.csv`
- `output_segmentation/cluster_summary_named.csv`
- `output_segmentation/marketing_actions.csv`
- `output_segmentation/top_products_by_cluster.csv`
- `output_segmentation/top_products_by_country_cluster.csv`
- `output_segmentation/segmentation_insights.txt`
- `output_segmentation/clustering_comparison.txt`

## Lưu ý
- Notebook đang cố định `K = 4` để dễ diễn giải business.
- Có một typo `cluster_od` trong phần export insight, nên sửa thành `cluster_id` nếu chạy lại toàn bộ notebook.
