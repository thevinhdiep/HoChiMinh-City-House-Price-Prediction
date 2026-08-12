# Model Card: BDS Price Prediction

## Current Training Workflow

Model card này được cập nhật sau refactor ML pipeline. Số liệu chính thức cho model mới sẽ nằm trong `ml/models/metadata_<run_id>.json` sau khi chạy:

```bash
python -m ml.train_model --activate
```

## Intended Use

Mô hình dự đoán giá rao bán BĐS TP.HCM theo các đặc trưng đã làm sạch: diện tích, quận/huyện, loại BĐS, mặt tiền, đường vào, kích thước, số tầng/phòng và missing flags.

API không nên hiển thị một giá tuyệt đối duy nhất. Output nên dùng `predicted_price_vnd` kèm `price_interval_vnd`, `confidence`, và `expected_error_range`.

## Key Design Decisions

- Target: `log1p(price_vnd)` để giảm ảnh hưởng extreme price.
- Split: `GroupShuffleSplit` theo `source_listing_id` cho train/test và train/validation.
- Model: `XGBRegressor` trong sklearn `Pipeline`.
- Categorical: one-hot encoding cho `district_normalized`, `property_type`.
- Target encoding: `median_type_district_price_m2`, median giá/m2 theo `(district_normalized, property_type)`, fit chỉ trên train.
- Removed feature: `area_x_is_dat`, vì tree-based model tự học interaction này qua split.
- Label audit: loại khỏi training các dòng `Đất` có `price_per_sqm` thấp bất thường dưới ngưỡng cấu hình.

## Required Metrics

Mỗi run phải report:

- Overall: `mean_mape`, `median_ape`, `p90_ape`, `wape`, `mae_vnd`, `rmse_vnd`, `r2`.
- Segment: cùng bộ metric theo `property_type`.
- Reports: `top_errors_<run_id>.csv` và `land_low_price_suspects_<run_id>.csv` để audit data quality.

## Known Limitations

- BĐS nhóm `Đất` thường thiếu thông tin pháp lý, vị trí chính xác, lộ giới và quy hoạch; đây là giới hạn dữ liệu lớn nhất.
- Giá rao bán có thể không phải giá giao dịch thật.
- Các dòng parse nhầm giá hoặc lẫn tin thuê có thể làm Mean MAPE/RMSE xấu mạnh.
- Mô hình không thay thế thẩm định giá chuyên nghiệp.

## Promotion Rule

Chỉ promote model mới khi:

- `median_ape` không xấu hơn model trước.
- `p90_ape` hoặc `rmse_vnd / mae_vnd` không tăng bất thường.
- Segment `Đất` không bị regression rõ rệt.
- Top errors đã được audit để phân biệt lỗi model và lỗi dữ liệu.
