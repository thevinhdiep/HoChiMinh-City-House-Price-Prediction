# 📊 Dashboard Tương tác — Báo cáo & Dự đoán Giá BĐS TP.HCM

Trực quan hóa toàn bộ quy trình Kỹ thuật dữ liệu (ELT) và Mô hình Học máy (XGBoost Regressor) cho thị trường Bất Động Sản TP.HCM thành **Dashboard tương tác 3 trang**, phục vụ khảo sát thị trường và định giá nhà đất thông minh.

**🌐 Xem trực tiếp:** [https://hcmc-house-price-prediction.streamlit.app/](https://hcmc-house-price-prediction.streamlit.app/)

**💡 Lưu ý:** Vì host trên server miễn phí của Streamlit, ứng dụng có thể chuyển sang trạng thái "ngủ đông" (sleeping) nếu không có lượt truy cập sau một thời gian. Nếu bạn gặp màn hình báo ngủ đông, chỉ cần click vào nút **"Yes, get this app back up!"** và đợi khoảng 1-2 phút để hệ thống khởi động lại!

**Nguồn dữ liệu:** Đọc trực tiếp từ `../data/processed/` (hơn 61,200 tin đăng BĐS TP.HCM đã qua làm sạch và chuẩn hóa).

---

## 🚀 Cài đặt & Khởi chạy

```bash
cd dashboard
pip install -r requirements.txt
python -m streamlit run Overview.py
```

Truy cập tại: `http://localhost:8501`

---

## 📑 Cấu trúc 3 Trang Dashboard

Để hỗ trợ người dùng và nhà đầu tư đưa ra quyết định nhanh chóng, hệ thống Dashboard được phân rã thành 3 trang chuyên biệt dưới đây. Mỗi trang đều tập trung vào việc trực quan hóa tương tác và các nhận định kinh doanh cốt lõi (Key Insights).

---

### 1. Executive Overview (Tổng quan Điều hành)

_Trang chính hiển thị bức tranh toàn cảnh về thị trường BĐS TP. Hồ Chí Minh._

- **Nội dung chính:** 4 thẻ chỉ số KPI cốt lõi (Tổng số BĐS, Giá trung vị, Đơn giá/m² trung vị, Diện tích trung vị), Biểu đồ xếp hạng đơn giá 22 Quận/Huyện, Biểu đồ cơ cấu nguồn cung theo Loại hình BĐS, Biểu đồ phân bố giá theo phân khúc (Boxplot) và Bảng tra cứu tin đăng chi tiết.

#### 💡 Key Insights:

- **Sự thống trị của phân khúc Nhà phố:** Trong hơn 61,200 tin đăng được phân tích, loại hình **Nhà** chiếm tỷ trọng áp đảo (**~63.6%** nguồn cung), tiếp theo là **Căn hộ chung cư (~21.3%)** và **Đất nền (~12.2%)**. Biệt thự chỉ chiếm khoảng **2.9%**, định hình đặc tính đô thị nén và nhu cầu an cư liền thổ cao tại TP.HCM.
- **Phân hóa cực đoan về đơn giá theo địa bàn:** 
  - Đơn giá trung vị tại các quận lõi trung tâm dẫn đầu tuyệt đối: **Quận 1 (>300 Triệu/m²)**, **Quận 3 (>230 Triệu/m²)** và **Quận 10 (>190 Triệu/m²)**.
  - Ngược lại, khu vực ngoại thành phía Tây và Bắc (Huyện Củ Chi, Cần Giờ, Bình Chánh) có mức đơn giá trung vị dao động từ **15 - 40 Triệu/m²**, chênh lệch hơn **10 - 20 lần** so với khu vực lõi.
- **Giá trung vị toàn thị trường:** Mức giá trung vị toàn thành phố đạt **~6.95 - 7.10 Tỷ VND** với diện tích sàn trung vị **70 - 72 m²**, cho thấy đây là mức ngân sách chuẩn của phần lớn giao dịch nhà ở thực tế của người dân đô thị.

---

### 2. Market Analytics (Phân tích Chuyên sâu & Xu hướng)

_Trang phân tích chuyên sâu về tương tác giữa các thuộc tính cấu trúc và hiện tượng phân phối lệch của giá trị BĐS._

- **Nội dung chính:** Biểu đồ so sánh Giá Trung Bình (Mean) vs Giá Trung Vị (Median) theo từng Quận, Biểu đồ phân tán (Scatter Plot) Tương quan Diện tích vs Giá bán, Biểu đồ phân cấp Đơn giá theo Độ rộng đường/hẻm, và Ma trận tương quan đặc trưng cấu trúc (Heatmap).

#### 💡 Key Insights:

- **Sự bóp méo nghiêm trọng của "Giá Trung Bình" (Mean vs. Median):**
  - Tại Quận 1 và Quận 3, giá **Mean** cao gấp **1.6 - 2.2 lần** so với giá **Median** (tỷ số Skew Ratio > 1.8x). Nguyên nhân xuất phát từ một nhóm nhỏ bất động sản siêu sang (biệt thự mặt phố, tòa nhà văn phòng) kéo lệch toàn bộ chỉ số trung bình của quận.
  - *Ý nghĩa thực tiễn:* Người mua nhà và chuyên viên phân tích nếu chỉ nhìn vào "Giá trung bình" sẽ bị ngộ nhận giá thị trường cao hơn nhiều so với giá trị giao dịch của đại đa số căn nhà bình dân.
- **Tương tác phi tuyến (Non-linear Interaction) giữa Diện tích và Loại hình:**
  - Đối với Căn hộ: Giá bán tăng gần như tuyến tính với diện tích sàn.
  - Đối với Đất nền và Biệt thự: Khi diện tích tăng vượt ngưỡng 200m², đơn giá/m² có xu hướng giảm nhẹ hoặc phân nhánh mạnh tùy theo vị trí mặt tiền, khẳng định sự cần thiết của các mô hình phi tuyến tính như XGBoost thay vì Hồi quy tuyến tính (OLS).
- **Quy luật "Hẻm xe hơi & Mặt tiền":** Đơn giá trung vị của các bất động sản có đường vào rộng **>5m** cao hơn từ **35% - 60%** so với các căn nhà nằm sâu trong hẻm nhỏ (<3m), phản ánh chính xác thị hiếu kinh doanh và lưu thông tại các đô thị lớn.

---

### 3. AI Price Estimator (Công cụ Định giá Nhà bằng AI)

_Trang công cụ hỗ trợ người dùng định giá bất động sản tự động theo thời gian thực sử dụng thuật toán XGBoost Pipeline._

- **Nội dung chính:** Form nhập liệu 8 tham số đặc trưng (Quận/Huyện, Loại hình, Diện tích, Mặt tiền, Đường vào, Số tầng, Phòng ngủ, Phòng tắm), Bộ giải mã Target Encoding kết hợp Missing Indicators, Kết quả dự đoán giá trị thị trường kèm khoảng dao động tin cậy (Confidence Interval), và Thước đo so sánh đối sánh (Benchmark) với trung vị khu vực.

#### 💡 Key Insights:

- **Hiệu năng Mô hình trên Tập Test Độc lập:**
  - Mô hình đạt **R² Score = 0.735**, giải thích được hơn **73.5%** độ biến thiên giá trị của thị trường BĐS TP.HCM.
  - **Median APE đạt 20.86%** và **Mean MAPE đạt 33.9%**, vượt trội hoàn toàn so với mô hình cơ sở (Baseline Median APE = 46.0%).
- **Chính sách Sai số và Độ tin cậy (Confidence Policy):**
  - **🟢 Nhà & Căn hộ (Độ tin cậy Cao):** Sai số kỳ vọng ổn định trong biên độ **±32%** nhờ thanh khoản tốt và mẫu dữ liệu dồi dào.
  - **🟡 Biệt thự (Độ tin cậy Trung bình):** Sai số kỳ vọng **±39%** do tính cá biệt cao về kiến trúc và nội thất.
  - **🔴 Đất nền (Độ tin cậy Thấp):** Biên độ dao động **±60%** do phụ thuộc nhiều vào yếu tố pháp lý, quy hoạch chi tiết và tiến độ hạ tầng chưa thể hiện hết trong tin đăng.
- **Tiếp cận Khoảng giá (Price Interval) thay vì Điểm đơn lẻ:** Thay vì chỉ cung cấp một con số cố định, mô hình tính toán vùng giá sàn và giá trần khả thi (ví dụ: `7.52 Tỷ VND [5.11 Tỷ → 9.93 Tỷ]`), giúp người mua và người bán có biên độ thương lượng an toàn và sát với thực tế giao dịch.

---
