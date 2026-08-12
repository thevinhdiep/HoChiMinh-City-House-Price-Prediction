"""Feature engineering for real-estate price models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

DISTRICT_COL = "district_normalized"
PROPERTY_TYPE_COL = "property_type"
PRICE_PER_SQM_COL = "price_per_sqm"
TYPE_DISTRICT_MEDIAN_COL = "median_type_district_price_m2"
UNKNOWN_CATEGORY = "Khác"

NUMERIC_FEATURES = [
    "area_m2",
    "frontage_m",
    "access_road_m",
    "width_m",
    "length_m",
    "floors",
    "bedrooms",
    "bathrooms",
    "floors_missing",
    "bedrooms_missing",
    "bathrooms_missing",
    TYPE_DISTRICT_MEDIAN_COL,
]

CATEGORICAL_FEATURES = [DISTRICT_COL, PROPERTY_TYPE_COL]
MODEL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


@dataclass
class TypeDistrictPriceEncoder(BaseEstimator, TransformerMixin):
    """Add train-only median price/m2 by (district, property_type)."""

    district_col: str = DISTRICT_COL
    property_type_col: str = PROPERTY_TYPE_COL
    price_per_sqm_col: str = PRICE_PER_SQM_COL
    output_col: str = TYPE_DISTRICT_MEDIAN_COL
    mapping_: dict[tuple[str, str], float] = field(default_factory=dict, init=False)
    fallback_by_type_: dict[str, float] = field(default_factory=dict, init=False)
    global_median_: float = field(default=np.nan, init=False)

    def fit(self, X: pd.DataFrame, y: Any = None) -> "TypeDistrictPriceEncoder":
        frame = self._normalize_categories(X)
        if self.price_per_sqm_col not in frame.columns:
            self.global_median_ = np.nan
            return self

        prices = pd.to_numeric(frame[self.price_per_sqm_col], errors="coerce")
        valid = frame.assign(_price_per_sqm=prices).dropna(
            subset=[self.district_col, self.property_type_col, "_price_per_sqm"]
        )
        valid = valid[valid["_price_per_sqm"] > 0]
        if valid.empty:
            self.global_median_ = np.nan
            return self

        grouped = valid.groupby([self.district_col, self.property_type_col])["_price_per_sqm"].median()
        self.mapping_ = {tuple(key): float(value) for key, value in grouped.items()}
        type_grouped = valid.groupby(self.property_type_col)["_price_per_sqm"].median()
        self.fallback_by_type_ = {str(key): float(value) for key, value in type_grouped.items()}
        self.global_median_ = float(valid["_price_per_sqm"].median())
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        frame = self._normalize_categories(X)
        keys = zip(frame[self.district_col], frame[self.property_type_col])
        encoded = [self.mapping_.get(tuple(key), np.nan) for key in keys]
        frame[self.output_col] = encoded

        missing_mask = frame[self.output_col].isna()
        if missing_mask.any():
            type_fallback = frame.loc[missing_mask, self.property_type_col].map(self.fallback_by_type_)
            frame.loc[missing_mask, self.output_col] = type_fallback

        frame[self.output_col] = frame[self.output_col].fillna(self.global_median_)
        return frame

    def _normalize_categories(self, X: pd.DataFrame) -> pd.DataFrame:
        frame = X.copy()
        for column in (self.district_col, self.property_type_col):
            if column not in frame.columns:
                frame[column] = UNKNOWN_CATEGORY
            frame[column] = frame[column].fillna(UNKNOWN_CATEGORY).astype(str).str.strip()
            frame.loc[frame[column] == "", column] = UNKNOWN_CATEGORY
        return frame


def normalize_missing_flag(values: pd.Series) -> pd.Series:
    """Convert bool/string/numeric missing flags to float 0/1."""
    if values.dtype == bool:
        return values.astype(float)

    normalized = values.fillna(False)
    if normalized.dtype == object:
        normalized = normalized.astype(str).str.strip().str.lower()
        normalized = normalized.map({"true": 1.0, "false": 0.0, "1": 1.0, "0": 0.0})
    return pd.to_numeric(normalized, errors="coerce").fillna(0.0).astype(float)


class ModelInputBuilder(BaseEstimator, TransformerMixin):
    """Prepare serving-compatible model inputs before preprocessing."""

    def __init__(self) -> None:
        self.price_encoder = TypeDistrictPriceEncoder()

    def fit(self, X: pd.DataFrame, y: Any = None) -> "ModelInputBuilder":
        frame = self._prepare_base_features(X)
        self.price_encoder.fit(frame, y)
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        frame = self._prepare_base_features(X)
        frame = self.price_encoder.transform(frame)
        for column in MODEL_FEATURES:
            if column not in frame.columns:
                frame[column] = np.nan
        return frame[MODEL_FEATURES]

    def _prepare_base_features(self, X: pd.DataFrame) -> pd.DataFrame:
        frame = X.copy()
        for column in ["floors", "bedrooms", "bathrooms"]:
            if column not in frame.columns:
                frame[column] = np.nan
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
            missing_col = f"{column}_missing"
            if missing_col not in frame.columns:
                frame[missing_col] = frame[column].isna()
            frame[missing_col] = normalize_missing_flag(frame[missing_col])

        for column in NUMERIC_FEATURES:
            if column == TYPE_DISTRICT_MEDIAN_COL:
                continue
            if column not in frame.columns:
                frame[column] = np.nan
            frame[column] = pd.to_numeric(frame[column], errors="coerce")

        return frame

    @property
    def target_encoding_summary(self) -> dict[str, Any]:
        encoder = self.price_encoder
        return {
            "encoding": "median price/m2 by (district_normalized, property_type)",
            "feature": TYPE_DISTRICT_MEDIAN_COL,
            "n_type_district_keys": len(encoder.mapping_),
            "n_type_fallbacks": len(encoder.fallback_by_type_),
            "global_median_price_m2": encoder.global_median_,
        }

