# 🗄️ Lưu trữ & Tiền xử lý Dữ liệu (SQL ELT)

## 🔎 1. Tổng quan Module

Quá trình làm sạch dữ liệu trong dự án này được thực hiện thông qua mô hình **ELT (Extract, Load, Transform)** ngay bên trong PostgreSQL, thay vì ETL bằng Python (Pandas). Điều này cho phép tận dụng tối đa sức mạnh của Database Engine để xử lý hàng vạn bản ghi một cách nhanh chóng và đảm bảo tính nguyên vẹn của dữ liệu gốc.

## 🔆 2. Kỹ thuật & Công cụ

| Vấn đề | Giải pháp & Công cụ |
|---|---|
| **Lưu trữ & Truy xuất** | Cơ sở dữ liệu PostgreSQL (chạy qua Docker Container). |
| **Cô lập dữ liệu thô** | Bảng `raw_listings` đóng vai trò là Landing Zone (vùng hạ cánh) để lưu toàn bộ text nguyên bản từ Scraper. |
| **Làm sạch phức tạp** | Sử dụng Stored Procedures và Regex tích hợp trong SQL (`SUBSTRING()`, `REGEXP_REPLACE()`) để trích xuất số liệu. |
| **Xử lý dị thường (Outliers)** | Chuẩn hóa các đơn vị "Tỷ", "Triệu" về định dạng VND chuẩn. Hợp nhất tên danh mục bị gõ sai lệch. |

## 📌 3. Quy trình Xử lý (Data Transformation)

### Bước 1: Nạp Dữ liệu (Loading)
Dữ liệu từ thư mục `data/raw/*.csv` được import trực tiếp vào bảng `raw_listings`. Lúc này, giá và diện tích đều là định dạng chuỗi tự do (VD: "5 tỷ rưỡi", "Tầm 40 m2").

### Bước 2: Bóc tách & Ép kiểu (Parsing & Casting)
Stored Procedure `sp_clean_listings` được gọi để thực thi luồng làm sạch:
* Chuyển đổi (Cast) chuỗi giá sang số nguyên VND.
* Cắt bỏ các ký tự thừa trong chuỗi diện tích để thu được số thực (m²).
* Trích xuất các tham số khác như: Số lầu, Mặt tiền (m), Đường hẻm (m) từ mô tả ngắn.

### Bước 3: Chuẩn hóa & Điền khuyết (Normalization)
* Quy chuẩn nhóm `property_type` về các nhãn thống nhất: *Nhà, Đất, Căn hộ, Biệt thự*.
* Mapping (ánh xạ) lại `district_normalized` cho khớp chuẩn danh sách Quận/Huyện TP.HCM.
* Lọc bỏ những bản ghi bị thiếu đồng thời cả Giá và Diện tích (không thể sử dụng cho mô hình).


### Bu?c 4: T?o Data Mart (M� h�nh h�a)
D? li?u s?ch cu?i c�ng du?c insert v�o b?ng \listings_mart\. B?ng n�y ch�nh l� Single Source of Truth (Ngu?n s? th?t duy nh?t) s? du?c Module ML n?p l�n d? hu?n luy?n m� h�nh.
