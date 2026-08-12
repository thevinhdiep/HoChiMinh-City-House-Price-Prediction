# Phân hệ Khám phá Dữ liệu (Exploratory Data Analysis)

Phân hệ này sử dụng Jupyter Notebook (`eda.ipynb`) làm môi trường tương tác để phân tích cấu trúc, phân phối và các mối quan hệ đa chiều của thị trường bất động sản. 

## Quy trình Khám phá Dữ liệu (EDA Workflow)

EDA là bước tiên quyết định hình các giả thuyết về feature engineering trước khi tiến hành xây dựng mô hình Học máy. Phân hệ bao quát 3 khía cạnh phân tích cốt lõi:

| Nhóm Phân tích | Phương pháp | Mục tiêu & Output mong đợi |
|---|---|---|
| **Phân tích Đơn biến (Univariate)** | Histogram, Boxplot để xem xét phân phối của Giá nhà và Diện tích. | Nhận diện độ lệch (Skewness). Đa số dữ liệu giá nhà có phân phối lệch phải (Right-skewed), cần chuyển đổi Log Transform. |
| **Phân tích Đa biến (Multivariate)** | Correlation Matrix (Ma trận tương quan), Scatter plots giữa Diện tích, Lộ giới, Mặt tiền đối với Giá bán. | Khẳng định những biến nào mang tín hiệu mạnh nhất (Signal-to-Noise Ratio). Xác định độ đa cộng tuyến. |
| **Phân tích Phân khúc & Địa lý** | Phân rã dữ liệu theo 4 loại hình (Căn hộ, Nhà, Đất, Biệt thự) và theo 21 Quận/Huyện. | Hiểu rõ sự phân hóa thị trường. Làm cơ sở cho chiến lược Target Encoding dựa trên giá trị trung vị của từng quận. |

## Công cụ trực quan hóa

Hệ thống sử dụng bộ công cụ khoa học dữ liệu mạnh mẽ nhất của hệ sinh thái Python:
- `pandas`: Thao tác và biến đổi Dataframe.
- `matplotlib` & `seaborn`: Dựng các biểu đồ tĩnh chất lượng cao, dễ dàng kiểm soát các trục phân phối và bảng màu (color palettes) để bóc tách các điểm dữ liệu dị biệt.

Dữ liệu đầu vào cho phân hệ này được kéo trực tiếp từ bảng `listings_mart` trong cơ sở dữ liệu PostgreSQL.
