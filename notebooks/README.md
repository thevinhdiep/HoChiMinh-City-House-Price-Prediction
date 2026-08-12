# 🔬 Phân tích Khám phá & Nghiên cứu (Notebooks)

## 🔎 1. Tổng quan Thư mục

Thư mục `notebooks` không chứa mã nguồn phục vụ trực tiếp cho quá trình Production (Sản xuất). Thay vào đó, đây là môi trường R&D (Nghiên cứu & Phát triển) độc quyền của Data Scientist. Tại đây, mọi giả thuyết về dữ liệu được kiểm định và các thuật toán làm sạch phức tạp được "phác thảo" (prototyping) trước khi đưa vào codebase chính thức.

## 🔆 2. Cấu trúc & Công cụ

| Thư mục con | Chức năng | Công cụ sử dụng |
|---|---|---|
| **`eda/`** | Phân tích Thống kê Mô tả, vẽ biểu đồ phân phối giá, tương quan (Correlation). | `Pandas`, `Matplotlib`, `Seaborn` |
| **`preprocessing/`** | Thử nghiệm các cụm Biểu thức chính quy (Regex) và logic ép kiểu (Casting). | `Pandas`, `Regex` |

## 📌 3. Vai trò trong Vòng đời Dự án

### Bước 1: Khám phá Dữ liệu (Discovery)
Khi Scraper trả về dữ liệu thô bị "nhiễu" nặng (ví dụ: gộp diện tích, giá và địa chỉ vào chung một câu mô tả). Data Scientist mở Jupyter Notebook tại đây để phân tích cấu trúc của các chuỗi văn bản hỗn loạn đó.

### Bước 2: Thử nghiệm Thuật toán (Prototyping)
Sử dụng Pandas để nháp thử các dòng code làm sạch dữ liệu, áp dụng các kỹ thuật thống kê để tìm ra khoảng IQR (Interquartile Range) nhằm chặn các dữ liệu quá bất thường (Outliers).

### Bước 3: Trực quan hóa Khám phá (Visual EDA)
Vẽ các biểu đồ Boxplot, Scatter plot để nhìn nhận rõ nét sự khác biệt về mặt bằng giá giữa các Quận/Huyện, cũng như độ phân tán của giá theo loại hình (Đất nền vs Căn hộ). Nhờ vậy, team ML mới quyết định được chiến lược Encode phù hợp (VD: Dùng Target Encoding cho biến Quận).

### Bước 4: Chính thức hóa (Formalization)
Khi các dòng code nháp trong Notebook chứng minh được tính hiệu quả (Chạy không sinh lỗi), chúng sẽ được tinh chỉnh (Refactor) và đem cấy vào bên trong Stored Procedures (`sql/`) hoặc Pipeline Python (`ml/`). Sau đó, các output của Notebooks được xóa trắng để tiết kiệm không gian Git.


