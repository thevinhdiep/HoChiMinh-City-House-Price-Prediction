# 📊 Dashboard Tương Tác — Báo Cáo Thị Trường Bất Động Sản TP.HCM

Trực quan hóa toàn bộ quy trình Kỹ thuật dữ liệu (ELT) và Mô hình Học máy (XGBoost Regressor) cho thị trường Bất Động Sản TP.HCM thành **Dashboard tương tác 3 trang** chuẩn Streamlit, phục vụ nhu cầu khảo sát thị trường và định giá nhà đất thông minh.

---

## 📑 Cấu trúc 3 Trang Dashboard

Hệ thống được thiết kế theo kiến trúc **Multi-page Streamlit**, phân tách rõ ràng giữa góc nhìn vĩ mô, phân tích chuyên sâu và công cụ định giá AI:

### 1. Executive Overview (Tổng quan Điều hành) — `Overview.py`
* **Nội dung chính:**
  * 4 Thẻ chỉ số KPI cốt lõi: Tổng số BĐS (61,200+ tin), Giá trung vị thị trường (7.10 Tỷ), Đơn giá trung vị (110 Triệu/m²), Diện tích trung vị (72 m²).
  * Biểu đồ xếp hạng Đơn giá trung vị theo 22 Quận / Huyện (Plotly Horizontal Bar).
  * Biểu đồ phân bổ cơ cấu nguồn cung theo Loại hình BĐS (Donut Chart).
  * Phân phối giá theo loại hình (Boxplot) và bảng tra cứu tin đăng chi tiết.
  * Bộ lọc linh hoạt bên Sidebar (theo Quận, Loại hình, Khoảng giá, Diện tích).

### 2. Market Analytics (Phân tích Chuyên sâu & Insights) — `pages/1_Market_Analytics.py`
* **Nội dung chính:**
  * **Sự bóp méo của "Giá Trung Bình" (Mean vs. Median):** Trực quan hóa độ lệch (Skew Ratio) giữa Mean và Median tại các quận trung tâm (Quận 1, Quận 3 chênh lệch 1.6x - 2.2x do ảnh hưởng của biệt thự/nhà phố cổ).
  * **Tương quan Diện tích & Hiệu ứng Loại hình:** Phân tích tương tác phi tuyến (Polynomial Interaction) giữa diện tích đất và đơn giá trên từng phân khúc.
  * **Phân cấp Độ rộng đường/hẻm:** So sánh đơn giá trung vị giữa các nhóm đường vào (<3m hẻm nhỏ, 3-5m hẻm ô tô, 5-10m đường rộng, >10m mặt tiền lớn).
  * **Ma trận tương quan đặc trưng cấu trúc:** Đánh giá mức độ ảnh hưởng của số tầng, phòng ngủ, mặt tiền đến giá trị tài sản.

### 3. AI Price Estimator (Công cụ Định giá Nhà bằng AI) — `pages/2_AI_Price_Prediction.py`
* **Nội dung chính:**
  * Giao diện nhập liệu thông số nhà ở trực quan (Quận/Huyện, Loại hình, Diện tích, Mặt tiền, Độ rộng đường vào, Số tầng, Số phòng ngủ, Phòng tắm).
  * **Inference trực tiếp từ mô hình XGBoost Pipeline** (đã qua Target Encoding & Missing Value Flagging).
  * Hiển thị kết quả định giá tức thì: Giá dự đoán thị trường (Tỷ VND), Đơn giá m² ước tính, Khoảng dao động hợp lý (Confidence Interval) và Badge Độ tin cậy (High / Medium / Low).
  * So sánh đối sánh (Benchmark) tự động với giá trung vị và đơn giá của khu vực tương ứng.

---

## 🚀 Cài đặt & Khởi chạy Cục bộ (Local)

### 1. Cài đặt môi trường
Khuyến nghị sử dụng Python 3.10+:

```bash
cd dashboard
pip install -r requirements.txt
```

### 2. Khởi chạy Dashboard
Chạy lệnh Streamlit từ thư mục gốc hoặc thư mục `dashboard`:

```bash
# Chạy từ thư mục gốc:
streamlit run dashboard/Overview.py

# Hoặc chạy từ trong thư mục dashboard:
cd dashboard
streamlit run Overview.py
```

Ứng dụng sẽ tự động mở tại: `http://localhost:8501`

---

## 🌐 Hướng Dẫn Deploy Lên Streamlit Community Cloud

Dự án đã được đóng gói độc lập (**Self-contained**), sẵn sàng deploy hoàn toàn miễn phí lên **Streamlit Community Cloud** chỉ với các bước sau:

1. **Commit & Push code lên GitHub:**
   ```bash
   git add dashboard/
   git commit -m "feat: add multi-page streamlit dashboard and standalone ML inference"
   git push origin main
   ```

2. **Truy cập Streamlit Community Cloud:**
   * Mở trình duyệt và truy cập: [https://share.streamlit.io/](https://share.streamlit.io/)
   * Đăng nhập bằng tài khoản GitHub của bạn (`thevinhdiep`).

3. **Tạo App mới (New App):**
   * Nhấn nút **"Create app"** hoặc **"New app"**.
   * Điền các thông tin:
     * **Repository:** `thevinhdiep/HoChiMinh-City-House-Price-Prediction`
     * **Branch:** `main`
     * **Main file path:** `dashboard/Overview.py`
     * **App URL (tùy chọn):** `hcm-house-price-prediction` (hoặc tên mong muốn để có domain dạng `https://hcm-house-price-prediction.streamlit.app/`).
   * Nhấn **"Deploy!"**.

4. **Hoàn tất:**
   * Hệ thống sẽ tự động đọc `dashboard/requirements.txt`, cài đặt thư viện và khởi chạy dashboard trong khoảng 1-2 phút.
   * Sau khi deploy thành công, bạn sẽ nhận được link public dạng `https://<ten-app>.streamlit.app/` để chia sẻ cho nhà tuyển dụng hoặc người dùng.
