"""
Market Analytics & Deep-Dive Insights Page.
Trang phân tích chuyên sâu các yếu tố cấu thành giá và quy luật định giá thị trường.
"""

from pathlib import Path
import sys
import streamlit as st

_DASHBOARD_DIR = Path(__file__).resolve().parent.parent
if str(_DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(_DASHBOARD_DIR))

import importlib
import utils.styles as styles
import utils.data_loader as data_loader
import utils.charts as charts

importlib.reload(styles)
importlib.reload(data_loader)
importlib.reload(charts)

import pandas as pd
from utils.styles import inject_css, section_header, insight_box, COLORS
from utils.data_loader import load_clean_data, get_district_stats
from utils.charts import mean_vs_median_grouped_bar, price_vs_area_scatter, factors_correlation_heatmap, road_width_bar

st.set_page_config(
    page_title="Phân Tích Chuyên Sâu | BĐS TP.HCM",
    page_icon="📊",
    layout="wide",
)

inject_css()

df = load_clean_data()
district_stats = get_district_stats(df)

# ==================== HEADER ====================
st.title("📊 Phân Tích Chuyên Sâu Thị Trường Bất Động Sản")
st.caption("Khám phá các yếu tố định giá cốt lõi, hiện tượng bóp méo giá trung bình và sự tương tác giữa các thuộc tính.")

# ==================== SECTION 1: MEAN VS MEDIAN ====================
section_header(
    title="1. Sự Bóp Méo Của 'Giá Trung Bình' (Mean vs. Median)",
    subtitle="Tại sao chỉ số Giá Trung Bình (Mean) thường gây ngộ nhận giá trị thực tế của thị trường?",
    icon="⚖️"
)

insight_box(
    title="Insight Phân Tích Thống Kê",
    content="""
    Trong phân phối giá nhà đất, các bất động sản siêu cao cấp (biệt thự Quận 1, Quận 3, Thảo Điền) kéo giá trị <b>Mean</b> 
    lên cao hơn rất nhiều so với đại đa số giao dịch. 
    Ở Quận 1 và Quận 3, giá Mean cao gấp <b>1.6 - 2.2 lần</b> so với Median. 
    Đây là lý do thuật toán Machine Learning sử dụng hàm mục tiêu tối ưu trên thang <code>log1p</code> 
    và đánh giá bằng chỉ số <b>MAPE / Median APE</b> thay vì RMSE đơn thuần.
    """
)

col_chart, col_skew = st.columns([7, 3])

with col_chart:
    st.plotly_chart(mean_vs_median_grouped_bar(district_stats, top_n=12), use_container_width=True)

with col_skew:
    st.markdown("**Top Quận có độ lệch (Skew Ratio = Mean / Median) cao nhất:**")
    skew_df = district_stats[["QuanHuyen", "mean_price_ty", "median_price_ty", "skew_ratio"]].head(8).copy()
    skew_df.columns = ["Quận", "Mean (Tỷ)", "Median (Tỷ)", "Tỷ số lệch"]
    st.dataframe(
        skew_df.style.format({
            "Mean (Tỷ)": "{:.1f}",
            "Median (Tỷ)": "{:.1f}",
            "Tỷ số lệch": "{:.2f}x"
        }),
        use_container_width=True,
        hide_index=True,
    )

# ==================== SECTION 2: AREA VS PRICE ====================
section_header(
    title="2. Tương Quan Diện Tích & Hiệu Ứng Loại Hình",
    subtitle="Diện tích tác động đến tổng giá bán như thế nào đối với từng loại hình tài sản?",
    icon="📐"
)

st.plotly_chart(price_vs_area_scatter(df), use_container_width=True)

st.info("""
💡 **Nhận xét tương tác:** 
Đất nền có độ dốc tăng giá theo diện tích khác hoàn toàn so với Căn hộ chung cư hay Nhà phố. 
Việc sử dụng các mô hình hồi quy tuyến tính đơn giản (Linear Regression) không thể nắm bắt được điểm giao cắt phi tuyến này, 
đòi hỏi mô hình cây quyết định Gradient Boosting (XGBoost) kết hợp các đặc trưng tương tác (Polynomial Interaction).
""")

# ==================== SECTION 3: ROAD WIDTH & STRUCTURAL FACTORS ====================
section_header(
    title="3. Yếu Tố Hẻm/Mặt Tiền & Ma Trận Tương Quan Cấu Trúc",
    subtitle="Ảnh hưởng của độ rộng đường vào và các thông số kiến trúc đến giá trị BĐS",
    icon="🛣️"
)

col_road, col_heatmap = st.columns([5, 5])

with col_road:
    st.markdown("#### 🚗 Phân cấp theo độ rộng đường vào:")
    st.plotly_chart(road_width_bar(df), use_container_width=True)

with col_heatmap:
    st.markdown("#### 🧩 Ma trận tương quan các biến số:")
    st.plotly_chart(factors_correlation_heatmap(df), use_container_width=True)
