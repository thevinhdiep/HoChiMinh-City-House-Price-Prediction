# 🖥️ Triển khai Ứng dụng & Giao diện (App)

## 🔎 1. Tổng quan Module

Module `app` đóng vai trò là "mặt tiền" (Frontend) của toàn bộ dự án. Nó cung cấp một giao diện trực quan và thân thiện, giúp người dùng cuối (End-users) như người mua nhà, nhà đầu tư có thể dễ dàng ước tính giá trị bất động sản thông qua vài thao tác click chuột mà không cần hiểu về code hay Machine Learning.

## 🔆 2. Kỹ thuật & Công cụ

| Tính năng | Giải pháp & Công cụ |
|---|---|
| **API Backend** | Sử dụng `FastAPI` (nằm trong thư mục `ml/api.py`) cung cấp endpoint `/predict` xử lý request siêu tốc. |
| **Giao diện Web** | Xây dựng hoàn toàn bằng `Streamlit` - framework Python tối ưu cho việc tạo Dashboard Data Science cực nhanh. |
| **Xác thực Dữ liệu** | Dùng `Pydantic` để kiểm tra tính hợp lệ (Validate) của các thông số người dùng nhập vào. |
| **Xử lý Bất đồng bộ** | Giao diện gọi API backend thông qua thư viện `requests` (hoặc `aiohttp`), cho phép xử lý không giật lag. |

## 📌 3. Quy trình Tương tác (User Flow)

### Bước 1: Khởi động hệ thống
FastAPI Backend được khởi chạy, tự động load file Model `.pkl` mới nhất vào bộ nhớ RAM (In-memory) để sẵn sàng phản hồi. Streamlit UI kết nối tới Backend thông qua cổng `8001`.

### Bước 2: Nhập liệu trên UI (Input)
Người dùng truy cập web và điền các thông số về căn nhà (Diện tích, Quận/Huyện, Loại hình, Số lầu...). Streamlit sẽ tự động đóng gói các giá trị này thành một chuỗi JSON chuẩn.

### Bước 3: Đẩy Request (Inference)
Chuỗi JSON được gửi (POST Request) sang endpoint `/predict` của API. Backend nhận dữ liệu, xử lý điền khuyết (Imputation) và đưa vào Mô hình XGBoost để nội suy mức giá.

### Bước 4: Trả kết quả (Response)
API trả lại kết quả gồm: Giá dự đoán chính xác (VND), Biên độ dao động kỳ vọng (High/Low) và Mức độ tin cậy (Confidence). Giao diện Streamlit nhận JSON trả về và render lên màn hình bằng các Widget trực quan, màu sắc nổi bật.

---

> 💡 **Phiên bản Dashboard Multi-page độc lập (Deploy Streamlit Cloud):**  
> Nếu bạn muốn trải nghiệm ứng dụng dạng **Dashboard đa trang trực quan** (kèm báo cáo phân tích thị trường, biểu đồ Plotly và tự nạp model XGBoost mà không cần khởi động FastAPI server), vui lòng xem tại thư mục [`dashboard/`](../dashboard/).



