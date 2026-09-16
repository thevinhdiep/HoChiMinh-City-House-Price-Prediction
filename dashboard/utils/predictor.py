"""Standalone ML Inference utility for XGBoost Price Prediction model."""

from __future__ import annotations
import json
from pathlib import Path
import sys
from typing import Any

import joblib
import numpy as np
import pandas as pd
import streamlit as st

# Ensure root directory is in sys.path so unpickling can find ml.features
_ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(_ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(_ROOT_DIR))

try:
    from ml.features import TypeDistrictPriceEncoder  # noqa: F401
except ImportError:
    pass


DEFAULT_CONFIDENCE_POLICY = {
    "Nhà": {"confidence": "high", "expected_error_rate": 0.32},
    "Căn hộ": {"confidence": "high", "expected_error_rate": 0.32},
    "Biệt thự": {"confidence": "medium", "expected_error_rate": 0.39},
    "Đất": {"confidence": "low", "expected_error_rate": 0.60},
    "Khác": {"confidence": "low", "expected_error_rate": 0.40},
}


def _resolve_model_paths() -> tuple[Path, Path]:
    """Find the latest model pickle and metadata file."""
    candidates = [
        _ROOT_DIR / "ml" / "models",
        Path("ml") / "models",
        Path("..") / "ml" / "models",
    ]
    models_dir = None
    for c in candidates:
        if c.exists() and list(c.glob("xgb_pipeline_*.pkl")):
            models_dir = c
            break

    if not models_dir:
        raise FileNotFoundError("Không tìm thấy thư mục chứa model ml/models")

    model_files = sorted(models_dir.glob("xgb_pipeline_*.pkl"))
    model_file = model_files[-1]

    run_id = model_file.stem.replace("xgb_pipeline_", "")
    metadata_file = models_dir / f"metadata_{run_id}.json"

    return model_file, metadata_file


@st.cache_resource(show_spinner="Đang nạp mô hình AI XGBoost...")
def load_model_and_metadata() -> tuple[Any, dict[str, Any]]:
    """Load the serialized model pipeline and metadata JSON into memory."""
    model_path, metadata_path = _resolve_model_paths()
    model = joblib.load(model_path)

    metadata = {}
    if metadata_path.exists():
        with metadata_path.open("r", encoding="utf-8") as f:
            metadata = json.load(f)

    return model, metadata


def format_vnd_currency(amount_vnd: float) -> str:
    """Format VND amount to human-readable text (Tỷ / Triệu)."""
    if amount_vnd >= 1e9:
        ty = amount_vnd / 1e9
        return f"{ty:,.2f} Tỷ VND"
    elif amount_vnd >= 1e6:
        trieu = amount_vnd / 1e6
        return f"{trieu:,.0f} Triệu VND"
    else:
        return f"{amount_vnd:,.0f} VND"


def predict_price(
    area_m2: float,
    property_type: str,
    district: str,
    frontage_m: float | None = None,
    access_road_m: float | None = None,
    floors: float | None = None,
    bedrooms: float | None = None,
    bathrooms: float | None = None,
) -> dict[str, Any]:
    """Perform house price prediction using the loaded XGBoost pipeline."""
    model, metadata = load_model_and_metadata()

    # Normalize categories
    norm_district = district.strip() if district else "Khác"
    norm_type = property_type.strip() if property_type else "Khác"

    is_land = 1.0 if norm_type == "Đất" else 0.0

    row = {
        "area_m2": float(area_m2),
        "frontage_m": float(frontage_m) if frontage_m and frontage_m > 0 else np.nan,
        "access_road_m": float(access_road_m) if access_road_m and access_road_m > 0 else np.nan,
        "width_m": np.nan,
        "length_m": np.nan,
        "floors": float(floors) if floors and floors > 0 else np.nan,
        "bedrooms": float(bedrooms) if bedrooms and bedrooms > 0 else np.nan,
        "bathrooms": float(bathrooms) if bathrooms and bathrooms > 0 else np.nan,
        "floors_missing": floors is None or floors <= 0,
        "bedrooms_missing": bedrooms is None or bedrooms <= 0,
        "bathrooms_missing": bathrooms is None or bathrooms <= 0,
        "district_normalized": norm_district,
        "property_type": norm_type,
        "source_listing_id": "dashboard_request",
        "price_per_sqm": np.nan,
        "is_dat": is_land,
        "area_x_is_dat": float(area_m2) * is_land,
        "median_district_price_m2": np.nan,
    }

    input_df = pd.DataFrame([row])
    log_pred = model.predict(input_df)[0]
    pred_vnd = float(np.expm1(log_pred))

    # Determine confidence policy
    policy = metadata.get("confidence_policy", DEFAULT_CONFIDENCE_POLICY)
    conf_spec = policy.get(norm_type, policy.get("Khác", DEFAULT_CONFIDENCE_POLICY["Khác"]))

    error_rate = float(conf_spec.get("expected_error_rate", 0.35))
    confidence_level = conf_spec.get("confidence", "medium")

    low_vnd = max(0.0, pred_vnd * (1 - error_rate))
    high_vnd = pred_vnd * (1 + error_rate)
    price_per_m2_vnd = pred_vnd / area_m2 if area_m2 > 0 else 0.0

    return {
        "predicted_price_vnd": pred_vnd,
        "predicted_price_ty": pred_vnd / 1e9,
        "predicted_price_formatted": format_vnd_currency(pred_vnd),
        "price_per_m2_trieu": (price_per_m2_vnd / 1e6),
        "price_per_m2_formatted": f"{(price_per_m2_vnd / 1e6):,.1f} Triệu/m²",
        "interval_low_ty": low_vnd / 1e9,
        "interval_high_ty": high_vnd / 1e9,
        "interval_low_formatted": format_vnd_currency(low_vnd),
        "interval_high_formatted": format_vnd_currency(high_vnd),
        "confidence": confidence_level,
        "error_rate": error_rate,
        "error_range_formatted": f"±{error_rate:.0%}",
        "run_id": metadata.get("run_id", "latest"),
        "metrics": metadata.get("metrics", {}),
    }
