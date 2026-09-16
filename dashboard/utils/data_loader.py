"""Data loading and caching utilities for the BDS HCMC dashboard."""

from pathlib import Path
import pandas as pd
import streamlit as st


def _resolve_data_path() -> Path:
    """Find the path to fulldata_clean.csv across different working directories."""
    candidates = [
        Path(__file__).resolve().parent.parent.parent / "data" / "processed" / "fulldata_clean.csv",
        Path("data") / "processed" / "fulldata_clean.csv",
        Path("..") / "data" / "processed" / "fulldata_clean.csv",
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError("Không tìm thấy file data/processed/fulldata_clean.csv")


@st.cache_data(show_spinner="Đang tải dữ liệu bất động sản TP.HCM...")
def load_clean_data() -> pd.DataFrame:
    """Load cleaned dataset and calculate convenient analytical columns."""
    path = _resolve_data_path()
    df = pd.read_csv(path)

    # Convert prices to convenient display units
    df["Gia_Ty"] = df["Gia"] / 1e9                 # Tỷ VND
    df["Gia_m2_Trieu"] = df["Gia_m2"] / 1e6        # Triệu VND / m²

    # Clean string labels
    df["QuanHuyen"] = df["QuanHuyen"].astype(str).str.strip()
    df["LoaiBDS"] = df["LoaiBDS"].astype(str).str.strip()

    # Drop extreme unphysical anomalies if any
    df = df[(df["Gia_Ty"] > 0.1) & (df["Gia_Ty"] <= 300)].copy()
    df = df[(df["DienTich"] >= 10) & (df["DienTich"] <= 2000)].copy()

    return df


@st.cache_data
def get_district_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Compute aggregated summary statistics per district."""
    stats = df.groupby("QuanHuyen").agg(
        total_listings=("MaTin", "count"),
        median_price_ty=("Gia_Ty", "median"),
        mean_price_ty=("Gia_Ty", "mean"),
        median_price_m2=("Gia_m2_Trieu", "median"),
        mean_price_m2=("Gia_m2_Trieu", "mean"),
        median_area=("DienTich", "median"),
    ).reset_index()

    stats["skew_ratio"] = stats["mean_price_ty"] / stats["median_price_ty"]
    stats = stats.sort_values(by="median_price_m2", ascending=False)
    return stats


@st.cache_data
def get_property_type_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Compute aggregated summary statistics per property type."""
    stats = df.groupby("LoaiBDS").agg(
        count=("MaTin", "count"),
        median_price_ty=("Gia_Ty", "median"),
        mean_price_ty=("Gia_Ty", "mean"),
        median_price_m2=("Gia_m2_Trieu", "median"),
        mean_price_m2=("Gia_m2_Trieu", "mean"),
        median_area=("DienTich", "median"),
    ).reset_index()

    total = stats["count"].sum()
    stats["percentage"] = (stats["count"] / total) * 100
    stats = stats.sort_values(by="count", ascending=False)
    return stats
