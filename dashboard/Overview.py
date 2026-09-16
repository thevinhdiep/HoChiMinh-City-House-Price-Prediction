"""
Executive Overview Dashboard.
Trang chính: Báo cáo Tổng quan Thị trường Bất Động Sản TP. Hồ Chí Minh.
"""

from pathlib import Path
import sys
import streamlit as st

# Setup python path to include dashboard directory
_DASHBOARD_DIR = Path(__file__).resolve().parent
if str(_DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(_DASHBOARD_DIR))

import importlib
import utils.styles as styles
import utils.data_loader as data_loader
import utils.charts as charts

importlib.reload(styles)
importlib.reload(data_loader)
importlib.reload(charts)

from utils.styles import inject_css, kpi_card, section_header, insight_box, COLORS
from utils.data_loader import load_clean_data, get_district_stats, get_property_type_stats
from utils.charts import district_ranking_bar, property_type_donut, price_boxplot_by_type

# Configure Streamlit page
st.set_page_config(
    page_title="BĐS TP.HCM | Executive Overview",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject custom UI styling
inject_css()

# Load cached data
try:
    df_raw = load_clean_data()
except Exception as e:
    st.error(f"Lỗi khi tải dữ liệu: {e}")
    st.stop()

# ==================== SIDEBAR FILTERS ====================
with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-header-box">
        <div style="font-size:1.5rem;margin-bottom:4px;">🏠</div>
        <div style="
            font-size:1.15rem;font-weight:800;
            background:linear-gradient(135deg, {COLORS['primary']}, {COLORS['secondary']});
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
        ">BĐS TP. HỒ CHÍ MINH</div>
        <div style="font-size:0.75rem;color:{COLORS['muted']};margin-top:2px;">Analytics & Machine Learning</div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🔍 Bộ lọc thị trường")

    all_districts = sorted(df_raw["QuanHuyen"].unique().tolist())
    selected_districts = st.multiselect(
        "Quận / Huyện",
        options=all_districts,
        default=[],
        placeholder="Tất cả 22 quận/huyện",
    )

    all_types = sorted(df_raw["LoaiBDS"].unique().tolist())
    selected_types = st.multiselect(
        "Loại hình BĐS",
        options=all_types,
        default=[],
        placeholder="Tất cả loại hình",
    )

    min_p, max_p = float(df_raw["Gia_Ty"].min()), float(min(100.0, df_raw["Gia_Ty"].quantile(0.99)))
    price_range = st.slider(
        "Khoảng giá (Tỷ VND)",
        min_value=0.0,
        max_value=100.0,
        value=(0.0, 100.0),
        step=1.0,
    )

    area_range = st.slider(
        "Khoảng diện tích (m²)",
        min_value=10,
        max_value=500,
        value=(10, 500),
        step=10,
    )

    st.markdown("---")
    st.caption("📌 **Nguồn dữ liệu:**Batdongsan, Nhadat24h, Alonhadat, Chợ Tốt, Mogi (đã qua pipeline ELT & Clean)")


# Apply filtering
filtered_df = df_raw.copy()
if selected_districts:
    filtered_df = filtered_df[filtered_df["QuanHuyen"].isin(selected_districts)]
if selected_types:
    filtered_df = filtered_df[filtered_df["LoaiBDS"].isin(selected_types)]

filtered_df = filtered_df[
    (filtered_df["Gia_Ty"] >= price_range[0]) & (filtered_df["Gia_Ty"] <= price_range[1]) &
    (filtered_df["DienTich"] >= area_range[0]) & (filtered_df["DienTich"] <= area_range[1])
]

# ==================== MAIN HEADER ====================
st.title("📊 Báo Cáo Thị Trường Bất Động Sản TP.HCM")
st.caption("Quy trình End-to-End: Web Crawling đa nguồn → ELT PostgreSQL → XGBoost Regressor → Streamlit Dashboard")

# ==================== KPI CARDS ====================
total_records = len(filtered_df)
median_price = filtered_df["Gia_Ty"].median() if total_records > 0 else 0
mean_price = filtered_df["Gia_Ty"].mean() if total_records > 0 else 0
median_m2 = filtered_df["Gia_m2_Trieu"].median() if total_records > 0 else 0
median_area = filtered_df["DienTich"].median() if total_records > 0 else 0

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card(
        title="Tổng số BĐS",
        value=f"{total_records:,}",
        delta=f"{(total_records / len(df_raw)):.1%} toàn tập dữ liệu",
        icon="📑",
        note="Dữ liệu tin đăng đã làm sạch"
    )
with c2:
    kpi_card(
        title="Giá Trung Vị (Median)",
        value=f"{median_price:.2f} Tỷ",
        delta=f"Mean: {mean_price:.2f} Tỷ",
        icon="💰",
        note="Trung vị phản ánh sát thực tế hơn"
    )
with c3:
    kpi_card(
        title="Đơn Giá Trung Vị",
        value=f"{median_m2:.1f} Tr/m²",
        delta="Triệu VND / m²",
        icon="📐",
        note="Chuẩn hóa theo diện tích sàn"
    )
with c4:
    kpi_card(
        title="Diện Tích Trung Vị",
        value=f"{median_area:.0f} m²",
        delta=f"Khoảng 10 - 500 m²",
        icon="📏",
        note="Phổ biến nhất thị trường"
    )

# ==================== CHARTS ROW 1 ====================
section_header(
    title="Bản Đồ Phân Hóa Đơn Giá & Cơ Cấu Loại Hình",
    subtitle="Khảo sát đơn giá trung vị theo từng địa bàn và tỷ lệ nguồn cung sản phẩm",
    icon="🗺️"
)

district_stats = get_district_stats(filtered_df)
type_stats = get_property_type_stats(filtered_df)

col_left, col_right = st.columns([6, 4])

with col_left:
    if not district_stats.empty:
        st.plotly_chart(district_ranking_bar(district_stats), use_container_width=True)
    else:
        st.info("Không có dữ liệu thỏa mãn bộ lọc hiện tại.")

with col_right:
    if not type_stats.empty:
        st.plotly_chart(property_type_donut(type_stats), use_container_width=True)

        st.markdown("**Bảng tổng hợp theo loại hình:**")
        preview_type = type_stats[["LoaiBDS", "count", "median_price_ty", "median_price_m2"]].copy()
        preview_type.columns = ["Loại hình", "Số lượng", "Giá TV (Tỷ)", "Đơn giá (Tr/m²)"]
        st.dataframe(
            preview_type.style.format({
                "Số lượng": "{:,}",
                "Giá TV (Tỷ)": "{:.2f}",
                "Đơn giá (Tr/m²)": "{:.1f}"
            }),
            use_container_width=True,
            hide_index=True,
        )

# ==================== INSIGHT & PRICE BOXPLOT ====================
section_header(
    title="Phân Phối Giá & Đặc Trưng Phân Khúc",
    subtitle="Đánh giá mức độ biến động giá giữa các phân khúc nhà ở và đất nền",
    icon="📈"
)

insight_box(
    title="Phát hiện cốt lõi từ dữ liệu (Market Skewness)",
    content="""
    Thị trường BĐS TP.HCM có sự phân hóa cực kỳ sâu sắc giữa các quận lõi (Quận 1, Quận 3, Quận 10) 
    và các quận vùng ven. Đặc biệt, phân khúc <b>Biệt thự</b> và <b>Nhà mặt phố</b> có khoảng giá trải dài 
    từ vài tỷ đến hàng trăm tỷ, khiến giá trị Trung bình (Mean) bị kéo lệch lên cao so với Giá trung vị (Median). 
    Do đó, các nhà đầu tư và người mua nhà nên ưu tiên theo dõi giá trị Trung vị để tránh bị 'ảo giá'.
    """
)

st.plotly_chart(price_boxplot_by_type(filtered_df), use_container_width=True)

# ==================== SAMPLE DATA TABLE ====================
with st.expander("🔎 Xem dữ liệu chi tiết mẫu (Top 100 tin đăng phù hợp)"):
    display_cols = ["TieuDe", "QuanHuyen", "LoaiBDS", "Gia_Ty", "DienTich", "Gia_m2_Trieu", "SoTang", "SoPhongNgu", "Nguon"]
    st.dataframe(
        filtered_df[display_cols].head(100).rename(columns={
            "TieuDe": "Tiêu đề",
            "QuanHuyen": "Quận/Huyện",
            "LoaiBDS": "Loại hình",
            "Gia_Ty": "Giá (Tỷ)",
            "DienTich": "DT (m²)",
            "Gia_m2_Trieu": "Đơn giá (Tr/m²)",
            "SoTang": "Số tầng",
            "SoPhongNgu": "Phòng ngủ",
            "Nguon": "Sàn BĐS",
        }),
        use_container_width=True,
        hide_index=True,
    )
