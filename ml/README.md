# 🤖 Machine Learning & Dự đoán Giá BĐS

## 🔎 1. Tổng quan Module

Module `ml` đảm nhận trọng trách cốt lõi của dự án: học hỏi từ tập dữ liệu quá khứ (Data Mart) để xây dựng một bộ máy AI có khả năng dự đoán giá bán của các bất động sản tại TP.HCM. 

Mô hình được tối ưu để hoạt động ổn định bất chấp việc dữ liệu thực tế có thể bị khuyết thiếu một số trường thông tin (VD: Khách hàng chỉ nhập diện tích và quận, không nhập mặt tiền).

## 🔆 2. Kỹ thuật & Công cụ

| Lĩnh vực | Kỹ thuật được sử dụng |
|---|---|
| **Thuật toán cốt lõi** | `XGBoost Regressor` - Cân bằng giữa tốc độ, độ chính xác và khả năng xử lý phi tuyến tính. |
| **Đóng gói Pipeline** | Sử dụng `Pipeline` và `ColumnTransformer` của `Scikit-Learn` để gói gọn quy trình tiền xử lý và dự đoán. |
| **Xử lý Biến phân loại** | Áp dụng `TargetEncoder` cho danh sách Quận/Huyện (biến High-Cardinality) và `OneHotEncoder` cho Loại hình BĐS. |
| **Xử lý Biến tương tác** | Dùng `PolynomialFeatures` để sinh ra các đặc trưng tương tác (VD: Diện tích × Loại hình). |

## 📌 3. Quy trình Huấn luyện (Training Flow)

### Bước 1: Nạp & Chia tách dữ liệu (Data Splitting)
Dữ liệu sạch được load từ `data/processed/`. Kỹ thuật `GroupShuffleSplit` được sử dụng nhằm đảm bảo các tin đăng trùng lặp từ cùng một nguồn (cùng ID) không bị rò rỉ (leak) chéo giữa tập Train và tập Test.

### Bước 2: Kỹ nghệ Đặc trưng (Feature Engineering)
Các logic từ file `features.py` được thực thi:
* **Missing Value Flagging**: Tạo thêm các cột nhị phân (0/1) để đánh dấu liệu thuộc tính (lầu, phòng tắm) có bị khuyết hay không.
* **Scaling & Encoding**: Biến đổi dữ liệu số và mã hóa dữ liệu chữ để XGBoost có thể hiểu được.

### Bước 3: Huấn luyện & Đánh giá (Modeling)
Thuật toán `XGBoost` tiến hành học các quy luật định giá. Kết quả đánh giá trên tập Test (MAE, R-squared) sẽ được lưu lại.

### Bước 4: Lưu trữ Mô hình (Serialization)
Pipeline hoàn chỉnh được lưu dưới định dạng `.pkl` qua thư viện `joblib` vào thư mục `models/`. File `metadata_...json` cũng được sinh ra kèm theo để ghi nhận ID, danh sách feature và metrics, phục vụ quá trình truy xuất (phục vụ API).


