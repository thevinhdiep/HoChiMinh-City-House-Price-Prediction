import requests
import streamlit as st

st.set_page_config(page_title="Định Giá BĐS TP.HCM", page_icon="🏠", layout="centered")

st.title("🏠 Trợ Lý Định Giá Bất Động Sản TP.HCM")
st.caption("Crawling → ETL → Machine Learning → FastAPI → Streamlit")

st.sidebar.header("Cấu hình API")
api_url = st.sidebar.text_input("API URL", "http://127.0.0.1:8001").rstrip("/")


def get_json(path: str) -> dict | None:
    try:
        response = requests.get(f"{api_url}{path}", timeout=3)
        if response.status_code != 200:
            st.sidebar.error(f"{path}: {response.status_code}")
            return None
        return response.json()
    except requests.RequestException as exc:
        st.sidebar.error(f"Không kết nối được API: {exc}")
        return None


health = get_json("/health")
model_info = get_json("/model-info") if health and health.get("status") == "ok" else None

if model_info:
    st.sidebar.success(f"Model: {model_info.get('run_id', 'unknown')}")
    metrics = model_info.get("metrics", {})
    if metrics:
        mape = metrics.get("mean_mape") or metrics.get("mape")
        median_ape = metrics.get("median_ape")
        r2 = metrics.get("r2")
        st.sidebar.write({"MAPE": mape, "Median APE": median_ape, "R2": r2})

    feature_engineering = model_info.get("feature_engineering", {})
    feature_name = feature_engineering.get("feature")
    if feature_name != "median_type_district_price_m2":
        st.sidebar.warning("API đang dùng model cũ hoặc metadata cũ. Hãy retrain bằng `python -m ml.train_model --activate` rồi restart API.")
else:
    st.sidebar.warning("Chưa đọc được model-info. Hãy đảm bảo FastAPI đang chạy.")

st.subheader("Thông tin Bất Động Sản")

property_types = ["Căn hộ", "Nhà", "Biệt thự", "Đất", "Khác"]
districts = [
    "Quận 1", "Quận 2", "Quận 3", "Quận 4", "Quận 5", "Quận 6", "Quận 7", "Quận 8",
    "Quận 9", "Quận 10", "Quận 11", "Quận 12", "Quận Bình Tân", "Quận Bình Thạnh",
    "Quận Gò Vấp", "Quận Phú Nhuận", "Quận Tân Bình", "Quận Tân Phú", "TP Thủ Đức",
    "Huyện Bình Chánh", "Huyện Cần Giờ", "Huyện Củ Chi", "Huyện Hóc Môn", "Huyện Nhà Bè",
]

col1, col2 = st.columns(2)
with col1:
    property_type = st.selectbox("Loại hình", property_types)
    district = st.selectbox("Quận/Huyện", districts)
    area_m2 = st.number_input("Diện tích (m²)", min_value=10.0, max_value=5000.0, value=50.0, step=1.0)
    floors = st.number_input("Số tầng", min_value=0, max_value=50, value=2, step=1)

with col2:
    frontage_m = st.number_input("Mặt tiền (m)", min_value=0.0, max_value=100.0, value=4.0, step=0.5)
    access_road_m = st.number_input("Đường vào (m)", min_value=0.0, max_value=50.0, value=5.0, step=0.5)
    bedrooms = st.number_input("Số phòng ngủ", min_value=0, max_value=20, value=2, step=1)
    bathrooms = st.number_input("Số phòng vệ sinh", min_value=0, max_value=20, value=2, step=1)

payload = {
    "area_m2": area_m2,
    "frontage_m": frontage_m if frontage_m > 0 else None,
    "access_road_m": access_road_m if access_road_m > 0 else None,
    "width_m": None,
    "length_m": None,
    "floors": floors if floors > 0 else None,
    "bedrooms": bedrooms if bedrooms > 0 else None,
    "bathrooms": bathrooms if bathrooms > 0 else None,
    "district_normalized": district,
    "property_type": property_type,
}

with st.expander("Payload gửi sang API"):
    st.json(payload)

if st.button("🔮 Dự đoán giá", type="primary"):
    try:
        response = requests.post(f"{api_url}/predict", json=payload, timeout=10)
        if response.status_code != 200:
            st.error(f"Lỗi API: {response.status_code} - {response.text}")
            st.stop()

        result = response.json()
        st.success("Dự đoán thành công")
        st.metric(
            label="Giá trị dự kiến",
            value=result.get("predicted_price_formatted"),
            delta=f"Biên độ: {result.get('expected_error_range')}",
        )

        interval = result.get("price_interval_formatted")
        if interval:
            st.write(f"Khoảng giá: **{interval.get('low')} → {interval.get('high')}**")

        confidence = result.get("confidence")
        if confidence == "high":
            st.info(f"Độ tin cậy: cao cho phân khúc {property_type}.")
        elif confidence == "medium":
            st.warning(f"Độ tin cậy: trung bình cho phân khúc {property_type}.")
        else:
            st.error(f"Độ tin cậy: thấp cho phân khúc {property_type}; nên xem như range tham khảo.")

        st.caption(f"Model metadata: {result.get('metadata_used', 'unknown')}")
    except requests.RequestException as exc:
        st.error(f"Không thể kết nối tới API: {exc}")
