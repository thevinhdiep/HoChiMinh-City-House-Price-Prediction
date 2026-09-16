"""
AI Price Prediction Page.
Công cụ định giá bất động sản tương tác dựa trên mô hình Machine Learning XGBoost.
"""

from pathlib import Path
import sys
import streamlit as st

_DASHBOARD_DIR = Path(__file__).resolve().parent.parent
if str(_DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(_DASHBOARD_DIR))

from utils.styles import inject_css, section_header, insight_box, COLORS
from utils.predictor import predict_price, load_model_and_metadata
from utils.data_loader import load_clean_data, get_district_stats

st.set_page_config(
    page_title="Định Giá Nhà AI | BĐS TP.HCM",
    page_icon="🔮",
    layout="wide",
)

inject_css()

# Load model metadata and district benchmarks
try:
    _, metadata = load_model_and_metadata()
    df = load_clean_data()
    district_stats = get_district_stats(df).set_index("QuanHuyen")
except Exception as e:
    st.error(f"Lỗi khởi động mô hình: {e}")
    st.stop()

# ==================== HEADER ====================
st.title("🔮 Trợ Lý Định Giá Bất Động Sản Bằng AI")
st.caption("Dự đoán giá trị thị trường bất động sản TP.HCM theo thời gian thực sử dụng thuật toán XGBoost Pipeline.")

# ==================== SIDEBAR MODEL METRICS ====================
with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-header-box">
        <div style="font-size:1.3rem;margin-bottom:4px;">🤖</div>
        <div style="font-size:1.05rem;font-weight:700;color:{COLORS['text']};">Mô Hình XGBoost</div>
        <div style="font-size:0.75rem;color:{COLORS['muted']};">Run ID: {metadata.get('run_id', '20260812_1227')}</div>
    </div>
    """, unsafe_allow_html=True)

    metrics = metadata.get("metrics", {})
    st.markdown("**Độ đo đánh giá trên tập Test:**")
    st.write({
        "R² Score": f"{metrics.get('r2', 0.7347):.3f}",
        "Mean MAPE": f"{metrics.get('mean_mape', 33.9):.1f}%",
        "Median APE": f"{metrics.get('median_ape', 20.86):.1f}%",
    })

    st.markdown("---")
    st.markdown("**Chính sách độ tin cậy (Confidence):**")
    st.markdown("""
    - 🟢 **Nhà phố / Căn hộ:** Độ tin cậy Cao (Sai số kỳ vọng ±32%)
    - 🟡 **Biệt thự:** Độ tin cậy Trung bình (Sai số kỳ vọng ±39%)
    - 🔴 **Đất nền:** Độ tin cậy Thấp (Biến động theo quy hoạch)
    """)

# ==================== INPUT FORM ====================
section_header(
    title="Nhập Thông Tin Chi Tiết Bất Động Sản",
    subtitle="Điền các thông số vị trí và cấu trúc căn nhà để AI tiến hành tính toán",
    icon="📝"
)

property_types = ["Nhà", "Căn hộ", "Biệt thự", "Đất", "Khác"]
districts = [
    "Quận 1", "Quận 2", "Quận 3", "Quận 4", "Quận 5", "Quận 6", "Quận 7", "Quận 8",
    "Quận 9", "Quận 10", "Quận 11", "Quận 12", "Quận Bình Tân", "Quận Bình Thạnh",
    "Quận Gò Vấp", "Quận Phú Nhuận", "Quận Tân Bình", "Quận Tân Phú", "TP Thủ Đức",
    "Huyện Bình Chánh", "Huyện Cần Giờ", "Huyện Củ Chi", "Huyện Hóc Môn", "Huyện Nhà Bè",
]

col1, col2 = st.columns(2)

with col1:
    prop_type = st.selectbox("1. Loại hình BĐS (*)", property_types, index=0)
    district = st.selectbox("2. Quận / Huyện (*)", districts, index=6)  # Default: Quận 7
    area = st.number_input("3. Diện tích sàn / đất (m²) (*)", min_value=10.0, max_value=2000.0, value=65.0, step=1.0)
    frontage = st.number_input("4. Mặt tiền (m) (nếu có)", min_value=0.0, max_value=50.0, value=4.0, step=0.5)

with col2:
    access_road = st.number_input("5. Độ rộng đường/hẻm vào (m)", min_value=0.0, max_value=50.0, value=4.5, step=0.5)
    floors = st.number_input("6. Số tầng (Số lầu)", min_value=0, max_value=30, value=3, step=1)
    bedrooms = st.number_input("7. Số phòng ngủ", min_value=0, max_value=20, value=3, step=1)
    bathrooms = st.number_input("8. Số phòng vệ sinh", min_value=0, max_value=20, value=3, step=1)

st.markdown("<br>", unsafe_allow_html=True)
btn_predict = st.button("🔮 Ước Tính Giá Trị Thị Trường", type="primary", use_container_width=True)

# ==================== PREDICTION RESULT ====================
if btn_predict:
    with st.spinner("AI đang giải mã các đặc trưng không gian và định giá..."):
        res = predict_price(
            area_m2=area,
            property_type=prop_type,
            district=district,
            frontage_m=frontage if frontage > 0 else None,
            access_road_m=access_road if access_road > 0 else None,
            floors=floors if floors > 0 else None,
            bedrooms=bedrooms if bedrooms > 0 else None,
            bathrooms=bathrooms if bathrooms > 0 else None,
        )

    section_header(
        title="Kết Quả Định Giá AI",
        subtitle=f"Được tạo từ Pipeline XGBoost kết hợp Target Encoding khu vực {district}",
        icon="🎯"
    )

    badge_class = f"badge-{res['confidence']}"
    confidence_label = {
        "high": "Cao (Phân khúc thanh khoản tốt)",
        "medium": "Trung bình (Biên độ định giá rộng)",
        "low": "Thấp (Cần tham khảo thêm quy hoạch thực địa)"
    }.get(res['confidence'], "Trung bình")

    # Large result card
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, rgba(30, 58, 138, 0.35), rgba(30, 41, 59, 0.7));
        border: 1px solid {COLORS['primary']};
        border-radius: 14px;
        padding: 24px 28px;
        margin: 20px 0;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3);
    ">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
            <span style="font-size:0.95rem; font-weight:600; color:{COLORS['muted']};">GIÁ TRỊ ƯỚC TÍNH THỊ TRƯỜNG</span>
            <span class="badge {badge_class}">Độ tin cậy: {confidence_label}</span>
        </div>
        <div style="font-size: 2.8rem; font-weight: 800; color: #FFFFFF; letter-spacing: -0.02em;">
            {res['predicted_price_formatted']}
        </div>
        <div style="font-size: 1.05rem; color: {COLORS['secondary']}; margin-top: 6px;">
            📐 Đơn giá ước tính: <b>{res['price_per_m2_formatted']}</b>
        </div>
        <div style="
            margin-top: 18px;
            padding-top: 14px;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
            font-size: 0.95rem;
            color: #CBD5E1;
        ">
            Khoảng dao động kỳ vọng ({res['error_range_formatted']}): 
            <b style="color:#F8FAFC;">{res['interval_low_formatted']}</b> 
            &nbsp;→&nbsp; 
            <b style="color:#F8FAFC;">{res['interval_high_formatted']}</b>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Benchmark against district median
    if district in district_stats.index:
        dist_bench = district_stats.loc[district]
        bench_median_ty = dist_bench["median_price_ty"]
        bench_median_m2 = dist_bench["median_price_m2"]

        diff_pct = ((res["predicted_price_ty"] - bench_median_ty) / bench_median_ty) * 100
        sign = "+" if diff_pct >= 0 else ""

        col_b1, col_b2, col_b3 = st.columns(3)
        with col_b1:
            st.metric("Giá trung vị tại " + district, f"{bench_median_ty:.2f} Tỷ", f"{sign}{diff_pct:.1f}% so với căn này")
        with col_b2:
            st.metric("Đơn giá trung vị khu vực", f"{bench_median_m2:.1f} Tr/m²", f"Căn này: {res['price_per_m2_formatted']}")
        with col_b3:
            st.metric("Mẫu tin BĐS tại " + district, f"{int(dist_bench['total_listings']):,} tin", "Dùng trong phân tích")

    with st.expander("🛠️ Chi tiết kỹ thuật & Dữ liệu đặc trưng đưa vào Pipeline"):
        st.json({
            "Input Attributes": {
                "district_normalized": district,
                "property_type": prop_type,
                "area_m2": area,
                "frontage_m": frontage,
                "access_road_m": access_road,
                "floors": floors,
                "bedrooms": bedrooms,
                "bathrooms": bathrooms,
            },
            "Model Metadata": {
                "run_id": res["run_id"],
                "algorithm": "XGBoost Regressor with Target Encoding",
                "loss_function": "Squared Error on log1p(price_vnd)",
            }
        })
