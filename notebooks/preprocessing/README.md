# Phân hệ Tiền xử lý Dữ liệu (Data Preprocessing Module)

Phân hệ này xử lý những khiếm khuyết dữ liệu phức tạp mà quá trình biến đổi bằng SQL tại tầng Database chưa thể giải quyết triệt để. Môi trường thực thi dựa trên Jupyter Notebook (`preprocessing_bds_hcm.ipynb`), sử dụng thư viện `pandas` kết hợp với Biểu thức chính quy (Regex).

## Kỹ thuật "Cứu vãn Dữ liệu" (Data Salvaging)

Vấn đề lớn nhất của dữ liệu bất động sản (đặc biệt là phân khúc Đất nền) là sự khuyết thiếu thông tin cấu trúc. Hơn 80% bản ghi không có trường dữ liệu độc lập cho Lộ giới (`access_road_m`) hoặc Mặt tiền (`frontage_m`).

Để giải quyết, hệ thống áp dụng kỹ thuật Text Mining chuyên sâu vào các trường văn bản tự do (Tiêu đề và Mô tả) do môi giới tự viết:

| Kỹ thuật áp dụng | Mô tả quy trình | Kết quả & Lợi ích |
|---|---|---|
| **Regex - Trích xuất Mặt tiền** | Tìm kiếm các chuỗi văn bản khớp với mẫu `mặt tiền [số]m`, `ngang [số] m`. | Tăng độ phủ (coverage) dữ liệu. Chuyển hóa văn bản thô thành biến số liên tục (Continuous Variable). |
| **Regex - Trích xuất Lộ giới** | Phân tích cụm từ `hẻm [số]m`, `đường vào [số] m`. Xử lý các biến thể từ ngữ. | Giảm tỷ lệ thiếu hụt (missing rate), tăng mật độ thông tin nạp vào thuật toán Học máy. |

## Quy trình Làm sạch và Chuẩn hóa 

Sau khi áp dụng Data Salvaging, pipeline tiếp tục thực hiện các bước làm sạch tiêu chuẩn:

| Bước xử lý | Hành động kỹ thuật | Mục tiêu |
|---|---|---|
| **1. Xử lý Missing Values** | Áp dụng luật (Heuristics) cơ bản cho các trường Số tầng, Số phòng. | Tạo nền tảng để XGBoost có thể hấp thụ dữ liệu một cách hiệu quả. |
| **2. Phát hiện Ngoại lai (Outlier Detection)** | Cắt tỉa (Clipping/Trimming) các bất động sản có mức giá hoặc diện tích phi lý (Ví dụ: 1m2 giá 1000 tỷ). | Đảm bảo đường bao phân phối (Distribution Boundary) hợp lý, tránh việc mô hình bị chệch (skew). |
| **3. Feature Engineering Cơ bản** | Rút trích quận/huyện, chuẩn hóa tên gọi phân khúc bất động sản. | Phân nhóm dữ liệu chính xác cho việc Target Encoding ở tầng ML sau này. |

Tập dữ liệu đầu ra cuối cùng được lưu trữ và nạp ngược lại cho hệ thống Machine Learning.
