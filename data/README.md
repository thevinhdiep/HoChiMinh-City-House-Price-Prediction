# Phân hệ Dữ liệu cục bộ (Local Data Storage Module)

Thư mục này đóng vai trò như một kho chứa (Storage Layer) trên hệ thống file cục bộ (Local Filesystem), quản lý các bộ dữ liệu thô (Raw Data), dữ liệu đã qua tiền xử lý, cũng như trạng thái hệ thống trong suốt quá trình thu thập.

## Cấu trúc Không gian Lưu trữ (Storage Architecture)

Hệ thống lưu trữ được phân hoạch (partitioned) rõ ràng nhằm cô lập dữ liệu thô và dữ liệu sạch, đảm bảo tính nguyên vẹn (Integrity) của chuỗi hành trình dữ liệu.

| Thư mục / Thành phần | Chức năng Kỹ thuật | Luồng Dữ liệu (Data Flow) |
|---|---|---|
| **`raw/`** | Lưu trữ các bản sao lưu (Backup) dạng CSV từ các Crawler. Chứa dữ liệu nguyên bản chưa bị thay đổi. | Output từ `CSVWriter` của Crawler ➡️ Dữ liệu dự phòng. |
| **`processed/`** | Chứa các Dataset đã qua làm sạch, khử nhiễu và Feature Engineering. | Output từ `Preprocessing Notebooks` ➡️ Input cho `Machine Learning`. |
| **`checkpoints/`** | Quản lý trạng thái bộ nhớ đệm (State Management). Các file JSON ghi nhận ID quận, số trang đang cào dở. | Output từ `CheckpointManager` ➡️ Input cho cơ chế Auto-Resume của Crawler. |
| **`logs/`** | Lưu trữ dấu vết thực thi (Execution Traces) của từng Spider độc lập. Dùng để giám sát tiến trình và bắt lỗi (Exception Handling). | Trích xuất từ Hệ thống Logging nội bộ. |

## Các Nguyên lý Quản trị Dữ liệu (Data Governance Policies)

- **Source of Truth (Nguồn Sự Thật):** Toàn bộ dự án xem PostgreSQL (`raw_listings` và `listings_mart`) là nguồn sự thật duy nhất. Dữ liệu CSV trong `data/raw/` chỉ đóng vai trò dự phòng thảm họa (Disaster Recovery).
- **Hợp nhất Dữ liệu (Consolidation):** Sau mỗi phiên cào hoàn chỉnh, dữ liệu rác hoặc các file bị phân mảnh theo thời gian phải được hợp nhất thành một file duy nhất cho mỗi nền tảng (Ví dụ: `batdongsan.csv`, `nhatot.csv`).
- **Bảo mật & Dung lượng (Security & Footprint):** Các thư mục chứa dữ liệu nhạy cảm của Crawler (Browser Profiles, Cookies, Cache) không được phép lưu trữ tại đây, mà phải được cách ly hoàn toàn tại thư mục ẩn `.browser_profiles` ở gốc dự án.
