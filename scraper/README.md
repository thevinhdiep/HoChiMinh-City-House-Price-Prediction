# 🕷️ Hệ thống Thu thập Dữ liệu (Web Crawler)

## 🔎 1. Tổng quan Module

Module `scraper` đảm nhiệm vai trò nền tảng trong dự án: **Thu thập dữ liệu thô (Raw Data)** từ các sàn giao dịch bất động sản trực tuyến. Do tính chất phức tạp của các website hiện đại (phân trang động, chặn bot, thay đổi cấu trúc), hệ thống được thiết kế linh hoạt, bền bỉ và tự động hóa cao.

## 🔆 2. Kỹ thuật & Công cụ

| Vấn đề | Giải pháp & Công cụ |
|---|---|
| **Mô phỏng người dùng thật** | Sử dụng `undetected_chromedriver` và `playwright` để qua mặt các cơ chế Anti-Bot. |
| **Quản lý Phiên (Session)** | Lưu trữ cấu hình trình duyệt tại `.browser_profiles` nhằm duy trì Cookies và Cache. |
| **Lưu trữ liên tục** | Dữ liệu được nối (append) trực tiếp vào 1 file CSV duy nhất trên mỗi nguồn (VD: `alonhadat.csv`) ngay khi cào xong, tránh rủi ro mất dữ liệu do crash. |
| **Chống Block IP** | Tích hợp cơ chế Rate-Limiting (giới hạn tốc độ) và thuật toán Retry Exponential Backoff. |

## 📌 3. Quy trình Thu thập (Execution Flow)

### Bước 1: Khởi tạo Engine
Hệ thống đọc danh sách các sàn giao dịch và quận/huyện mục tiêu từ file `config.py`. Trình duyệt ẩn danh (Stealth Browser) được kích hoạt và nạp profile có sẵn.

### Bước 2: Khai phá dữ liệu (Spidering)
Spider tương ứng với từng sàn (ví dụ: `BatdongsanSpider`) sẽ điều hướng qua các trang danh sách (Pagination). Tại mỗi trang, Spider trích xuất URL của từng tin đăng và đi sâu vào trang chi tiết.

### Bước 3: Phân tích & Trích xuất (Parsing)
Sử dụng BeautifulSoup / Xpath để cạo (scrape) các thông tin chuẩn:
* Tiêu đề, Giá bán, Diện tích
* Vị trí (Quận/Huyện, Đường)
* Thông số kỹ thuật (Số lầu, Phòng ngủ, Mặt tiền, Hẻm)


### Bu?c 4: Luu tr? t?c th?i (Storage)
M?i tin dang sau khi b�c t�ch s? ngay l?p t?c du?c class \CSVWriter\ d?y v�o file CSV trong thu m?c \data/raw/\. C�c tru?ng d? li?u tr?ng s? du?c d? nguy�n nh?m ph?c v? qu� tr�nh Imputation ? bu?c sau (SQL).
