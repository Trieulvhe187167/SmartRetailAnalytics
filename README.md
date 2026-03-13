# Project G1

## Tổng quan
Dự án này phân tích bộ dữ liệu `Online Retail` theo 6 hướng chính:

1. Làm sạch và chuẩn hóa dữ liệu giao dịch
2. Khai phá association rules để tìm cơ hội cross-sell / bundle
3. Phân cụm khách hàng bằng RFM mở rộng
4. Dự đoán churn bằng mô hình học máy
5. Demo recommendation pipeline
6. Trực quan hóa dữ liệu đã clean

## Pipeline chính
1. `notebooks/01_data_cleaning.ipynb`
2. `notebooks/02_association_rules.ipynb`
3. `notebooks/03_customer_segmentation.ipynb`
4. `notebooks/04_predictive_modeling.ipynb`
5. `notebooks/demo_recommendation.ipynb`

Notebook `notebooks/clean_data_visualization.ipynb` là phần bổ sung để làm hình cho báo cáo.

## Đầu ra quan trọng
### Data clean
- `data_clean/clean_transactions.csv`
- `data_clean/basket_by_invoice.csv`
- `data_clean/rfm_features.csv`
- `data_clean/customer_model_data.csv`

### Association rules
- `output_rules/rules_global.csv`
- `output_rules/rules_by_country/*.csv`
- `output_rules/top20_rules_business.csv`

### Segmentation
- `output_segmentation/customers_with_cluster.csv`
- `output_segmentation/cluster_profile.csv`
- `output_segmentation/cluster_summary_named.csv`
- `output_segmentation/top_products_by_cluster.csv`
- `output_segmentation/top_products_by_country_cluster.csv`

### Predictive modeling
- `output_modeling/model_metrics.csv`
- `output_modeling/best_model.pkl`
- `output_modeling/business_insights.csv`
- `output_modeling/churn_predictions_test.csv`

### Recommendation demo
- `output_modeling/demo_customer_context.csv`
- `output_modeling/demo_recommendation_sample.csv`

## Kết quả hiện tại
- Segmentation đang dùng `K = 4`
- Predictive modeling hiện đang chọn `Decision Tree`
- Feature nổi bật của model hiện tại là `Recency`
- Demo recommendation đã ghép được segmentation + rules + top products

## Tài liệu đi kèm
- `README_01_data_cleaning.md`
- `README_02_association_rules.md`
- `README_03_customer_segmentation.md`
- `README_04_predictive_modeling.md`
- `README_demo_recommendation.md`
- `README_data_rules.md`

## Lưu ý
- Nếu chạy notebook 04 với feature `Recency` trong khi label churn cũng được tạo từ `Recency`, kết quả có thể bị target leakage.
- Notebook 03 hiện có một typo `cluster_od` trong phần export insight.
