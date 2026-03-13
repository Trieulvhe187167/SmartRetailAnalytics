# README - 04_predictive_modeling.ipynb

## Mục đích
Notebook này là phần predictive modeling của TV4, dùng để dự đoán khách hàng có churn hay không.

## Đầu vào
- `data_clean/customer_model_data.csv`

## Xử lý chính
- Kiểm tra cột đầu vào bắt buộc
- Tách feature và label `churn`
- One-hot encode `Country`
- Chuẩn hóa numeric features cho Logistic Regression
- Train 3 model: Logistic Regression, Decision Tree, Random Forest
- Đánh giá bằng Accuracy, Precision, Recall, F1, ROC-AUC
- In `classification_report`
- Vẽ confusion matrix, ROC curve, feature importance
- Chọn best model và lưu artifact

## Đầu ra
- `output_modeling/model_metrics.csv`
- `output_modeling/best_model.pkl`
- `output_modeling/business_insights.csv`
- `output_modeling/churn_predictions_test.csv`
- `report_assets/modeling/*.png`

## Lưu ý
- Label churn hiện tại được tạo từ `Recency > 90`, nên nếu vẫn dùng `Recency` làm feature thì có nguy cơ target leakage.
- File `.pkl` là một `Pipeline` của scikit-learn, gồm cả preprocessing và model.
