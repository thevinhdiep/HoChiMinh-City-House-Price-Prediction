# 📊 Hệ thống Phân tích & Dự đoán Giá Bất Động Sản TP.HCM

## 🔎 1. Tổng quan dự án

Dự án thực hiện quy trình kỹ thuật dữ liệu toàn diện (End-to-End) về thị trường bất động sản tại TP. Hồ Chí Minh. Quy trình được triển khai qua các giai đoạn chính:

* **Thu thập dữ liệu (Web Crawling):** Thu thập dữ liệu từ 5 nền tảng bất động sản hàng đầu tại Việt Nam: `Batdongsan.com.vn`, `Nhadat24h`, `Alonhadat`, `Chợ Tốt` và `Mogi`.
* **Tiền xử lý dữ liệu (Data Preprocessing & ELT):** Làm sạch dữ liệu thô (raw data) trực tiếp bên trong PostgreSQL thông qua Stored Procedures. Trích xuất các tham số từ chuỗi văn bản tự do bằng Regex, chuẩn hóa đơn vị giá (VND) và loại bỏ ngoại lai.
* **Xây dựng Mô hình (Machine Learning):** Sử dụng thuật toán XGBoost kết hợp với kỹ thuật Target Encoding cho biến Quận/Huyện để xây dựng mô hình định giá nhà dựa trên các thuộc tính cấu trúc và vị trí.
* **Triển khai Ứng dụng (Deployment):** Đóng gói mô hình học máy thành RESTful API với FastAPI và phục vụ giao diện người dùng trực quan thông qua Streamlit.

| Giai đoạn | 1. Thu thập dữ liệu | 2. Tiền xử lý (ELT) | 3. Machine Learning | 4. Triển khai Ứng dụng |
|---|---|---|---|---|
| **Công cụ** | Python, Selenium, Playwright | PostgreSQL, Pandas | XGBoost, Scikit-Learn | FastAPI, Streamlit |

> 💡 **Lưu ý dành cho Nhà tuyển dụng / Technical Reviewer:**
> * File `README.md` này đóng vai trò là **Báo cáo Tổng quan (Executive Summary)** trình bày luồng dự án và các phát hiện chính.
> * 🌐 **Xem Dashboard trực tiếp:** [https://hcmc-house-price-prediction.streamlit.app/](https://hcmc-house-price-prediction.streamlit.app/)
> * 📁 **Báo cáo chi tiết Dashboard & Insights:** [`dashboard/README.md`](./dashboard/README.md)



---

## 🔆 2. Kỹ năng được thể hiện

| Kỹ năng | Công cụ / Kỹ thuật |
|---|---|
| **Data Engineering** | Tự động hóa trình duyệt (Selenium/Playwright), Web Crawling đa nguồn, Thiết kế schema PostgreSQL, ELT pipelines. |
| **Tiền xử lý dữ liệu** | Xử lý dữ liệu khuyết, biểu thức chính quy (Regex), làm sạch & chuẩn hóa trực tiếp bằng SQL. |
| **Machine Learning** | Xử lý biến phân loại (High-Cardinality Target Encoding), Feature Engineering, Gradient Boosting (XGBoost). |
| **Software Engineering** | Thiết kế hướng đối tượng (OOP), REST API (FastAPI), Giao diện Web (Streamlit), Dependency Injection. |

---

## 📌 3. Quy trình thực hiện

### 3.1. Thu thập dữ liệu (Web Crawling)

Hệ thống crawler được thiết kế đa luồng, có cơ chế ẩn danh (anti-detection) lưu session bằng browser profiles. Dữ liệu được trích xuất an toàn và lưu nối đuôi vào 1 file CSV duy nhất trên mỗi nguồn (VD: `alonhadat.csv`) để tránh mất mát dữ liệu khi crash.

> 📁 **Xem chi tiết Source Code và Tài liệu crawler tại:** [`scraper/`](./scraper/)

### 3.2. Tiền xử lý dữ liệu (ELT & Preprocessing)

Thay vì dùng Pandas, dữ liệu thô được nạp thẳng vào PostgreSQL. Các Stored Procedures xử lý các tác vụ phức tạp:
* Cắt bỏ các ký tự thừa trong chuỗi diện tích, ép kiểu chuỗi giá (VD: "5.5 tỷ") về số nguyên VND.
* Hợp nhất tên danh mục bị gõ sai lệch và lọc bỏ các bản ghi khuyết cả Giá lẫn Diện tích.

**Kết quả:** Hệ thống cô lập vùng Landing Zone (Raw) và vùng Data Mart (Clean), tạo ra Single Source of Truth cho toàn bộ dự án.

> 📁 **Xem chi tiết Source Code và SQL Scripts tại:** [`sql/`](./sql/)

### 3.3. Xây dựng Mô hình Dự đoán (Machine Learning)

Sử dụng tập dữ liệu đã chuẩn hóa để huấn luyện mô hình XGBoost. Pipeline thực hiện chia tách tập train/test theo ID (GroupShuffleSplit) để tránh rò rỉ (leakage). Mô hình sau khi huấn luyện được tuần tự hóa bằng `joblib` để sẵn sàng đưa vào môi trường Production.

> 📁 **Xem chi tiết Source Code và Pipeline tại:** [`ml/`](./ml/)

### 3.4. Triển khai Giao diện Web & Dashboard (App & Cloud Deployment)

* **Standalone Streamlit Dashboard (`dashboard/`):** Hệ thống Dashboard tương tác 3 trang (Overview, Market Analytics, AI Estimator) được đóng gói độc lập, nạp trực tiếp mô hình XGBoost vào bộ nhớ (`@st.cache_resource`) để sẵn sàng deploy 1-click lên **Streamlit Community Cloud**.
* **Microservices API (`app/` + `ml/api.py`):** Phục vụ mô hình thông qua RESTful FastAPI và giao diện Client kết nối qua HTTP.

> 📁 **Xem chi tiết Dashboard Streamlit tại:** [`dashboard/`](./dashboard/)  
> 📁 **Xem chi tiết API & Client tại:** [`app/`](./app/) và [`ml/`](./ml/)

---

## 📈 4. Các kết quả phân tích chính (Key Insights)

Quá trình làm sạch dữ liệu và quá trình mô hình XGBoost học các quy luật định giá đã bộc lộ nhiều điểm mù của thị trường thông tin BĐS trực tuyến tại TP.HCM:

### 4.1. Insight Thống kê: Sự bóp méo của "Giá trung bình" (Mean vs Median)
* Tồn tại sự chênh lệch khổng lồ giữa Giá trung bình (Mean) và Trung vị (Median) ở các phân khúc "Nhà phố" và "Biệt thự". Một số ít các bất động sản siêu sang tại Quận 1, Quận 2 (Thủ Đức) đã kéo lệch toàn bộ chỉ số trung bình của thị trường.
* Trong mô hình, việc chỉ sử dụng MAE (Mean Absolute Error) chưa phản ánh đúng độ chính xác với các căn nhà "vừa túi tiền". Do đó, MAPE (Mean Absolute Percentage Error) là thang đo thực tế hơn.

### 4.2. Insight Thị trường: Yếu tố định giá cốt lõi
* **Vị trí là vua:** Thuật toán ghi nhận tầm quan trọng cực lớn của biến `district_normalized`. Đơn giá tại các quận lõi trung tâm (Q1, Q3) và khu Đông (Thủ Đức) có sự phân cấp tuyến tính rất rõ so với khu vực ngoại thành (Bình Chánh, Hóc Môn).
* **Hiệu ứng Loại hình:** Có sự tương tác mạnh mẽ (Interaction) giữa loại hình BĐS và Diện tích. Ví dụ: Đất nền thuần túy có mức tăng giá/m2 khác hoàn toàn so với Căn hộ chung cư, khiến cho việc dùng chung một hệ số tuyến tính (Linear Regression) là không khả thi.

### 4.3. Đánh giá Chất lượng Dữ liệu (Data Quality)
* **Missing Values cục bộ:** Các thông số kiến trúc như `Số phòng tắm`, `Số lầu` thường bị người bán (môi giới) bỏ trống khi đăng tin trực tuyến (tỷ lệ khuyết >40%). Mô hình XGBoost phải học cách sử dụng cờ báo khuyết (Missing Indicators) để nội suy giá trị.
* **Nhiễu loạn đơn vị:** Sự cẩu thả trong việc nhập liệu trên các sàn giao dịch (nhập lộn giữa "Triệu" và "Tỷ") buộc hệ thống ELT phải sử dụng Regex phức tạp kết hợp ranh giới logic để nắn chỉnh lại dữ liệu.

---

## 🔗 5. Cấu trúc dự án & Liên kết chính
Dự án được tổ chức chặt chẽ theo các module độc lập:

```text
HoChiMinh-City-House-Price-Analysis/
├── dashboard/             # Dashboard Streamlit tương tác 3 trang (Deploy Cloud)
│   ├── .streamlit/        # Cấu hình Theme Dark mode
│   ├── pages/             # 1_Market_Analytics.py & 2_AI_Price_Prediction.py
│   ├── utils/             # Data Loader, XGBoost Predictor, Visuals
│   ├── Overview.py        # Entrypoint chính (Executive Dashboard)
│   ├── requirements.txt   # Dependencies tối ưu riêng cho Streamlit Cloud
│   └── README.md
├── app/                   # Giao diện người dùng cuối (Client API)
│   ├── main.py            # Dashboard Streamlit phục vụ End-User
│   └── README.md
├── data/                  # Thư mục chứa dữ liệu
│   └── raw/               # Chứa các file CSV nối đuôi từ Scraper
├── ml/                    # Pipeline Machine Learning
│   ├── models/            # Lưu trữ file Model (.pkl) sau khi Train
│   ├── reports/           # Kết quả độ đo, MAE, R2 sau khi đánh giá
│   ├── api.py             # FastAPI Backend phục vụ truy vấn
│   ├── features.py        # Logic Feature Engineering
│   ├── model_training.ipynb # Jupyter Notebook thực thi quy trình Train
│   └── README.md
├── notebooks/             # Môi trường R&D, Phân tích dữ liệu (EDA)
│   ├── eda/               # Jupyter Notebook phân tích thống kê
│   ├── preprocessing/     # Nơi nháp thuật toán làm sạch (Regex)
│   └── README.md
├── scraper/               # Hệ thống cào dữ liệu (Web Crawler)
│   ├── engine/            # Stealth browser (Undetected Chromedriver)
│   ├── spiders/           # Logic cào bóc tách DOM từng sàn BĐS
│   ├── storage/           # Module nối file liên tục ra CSV
│   ├── main.py            # Entrypoint chạy Crawler đa luồng
│   └── README.md
├── sql/                   # Kiến trúc ELT
│   ├── 01_init.sql        # Khởi tạo Table (Landing & Data Mart)
│   ├── 02_transform.sql   # Stored Procedures làm sạch tự động
│   └── README.md
├── docker-compose.yml     # Khởi tạo Postgres Database
├── requirements.txt       # Quản lý thư viện dependencies
└── README.md              # Báo cáo Tổng quan Dự án (Executive Summary)
```