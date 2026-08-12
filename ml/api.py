"""FastAPI inference service for the BDS price model."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

logger = logging.getLogger("bds-price-api")

app = FastAPI(
    title="BDS Price Prediction API",
    description="Predict TP.HCM real-estate prices with the packaged ML pipeline.",
    version="2.0",
)

model: Any = None
metadata: dict[str, Any] = {}
loaded_model_path: Path | None = None

DEFAULT_CONFIDENCE_POLICY = {
    "Nhà": {"confidence": "high", "expected_error_rate": 0.32},
    "Căn hộ": {"confidence": "high", "expected_error_rate": 0.32},
    "Biệt thự": {"confidence": "medium", "expected_error_rate": 0.39},
    "Đất": {"confidence": "low", "expected_error_rate": 0.60},
    "Khác": {"confidence": "low", "expected_error_rate": 0.40},
}


def _models_dir() -> Path:
    return Path(__file__).resolve().parent / "models"


def _run_id_from_model_path(path: Path) -> str:
    return path.stem.replace("xgb_pipeline_", "")


def _configured_run_id() -> str | None:
    return os.getenv("BDS_MODEL_RUN_ID") or os.getenv("ACTIVE_MODEL_RUN_ID")


def _find_model_path(models_dir: Path, run_id: str | None) -> Path:
    if run_id:
        model_path = models_dir / f"xgb_pipeline_{run_id}.pkl"
        if not model_path.exists():
            raise FileNotFoundError(f"Model run_id '{run_id}' was not found: {model_path}")
        return model_path

    model_paths = sorted(models_dir.glob("xgb_pipeline_*.pkl"), key=_run_id_from_model_path)
    if not model_paths:
        raise FileNotFoundError(f"No model files found in {models_dir}")
    return model_paths[-1]


def _load_metadata(models_dir: Path, run_id: str) -> dict[str, Any]:
    metadata_path = models_dir / f"metadata_{run_id}.json"
    if not metadata_path.exists():
        return {"run_id": run_id, "features": [], "metrics": {}}

    with metadata_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_model() -> None:
    global loaded_model_path, metadata, model

    models_dir = _models_dir()
    model_path = _find_model_path(models_dir, _configured_run_id())
    run_id = _run_id_from_model_path(model_path)

    model = joblib.load(model_path)
    metadata = _load_metadata(models_dir, run_id)
    loaded_model_path = model_path
    logger.info("Loaded model %s", model_path.name)


@app.on_event("startup")
def startup_event() -> None:
    load_model()


class PredictionRequest(BaseModel):
    area_m2: float = Field(..., gt=0, le=5000, description="Area in square meters")
    district_normalized: str = Field(..., min_length=1, description="District name, e.g. Quận 7")
    property_type: str = Field(..., min_length=1, description="Nhà, Căn hộ, Biệt thự, Đất, Khác")
    frontage_m: float | None = Field(None, ge=0, le=100)
    access_road_m: float | None = Field(None, ge=0, le=100)
    width_m: float | None = Field(None, gt=0, le=100)
    length_m: float | None = Field(None, gt=0, le=500)
    floors: float | None = Field(None, ge=0, le=100)
    bedrooms: float | None = Field(None, ge=0, le=100)
    bathrooms: float | None = Field(None, ge=0, le=100)


def _request_to_dict(req: PredictionRequest) -> dict[str, Any]:
    if hasattr(req, "model_dump"):
        return req.model_dump()
    return req.dict()


def _prepare_input(req: PredictionRequest) -> pd.DataFrame:
    row = _request_to_dict(req)
    row["district_normalized"] = row["district_normalized"].strip() or "Khác"
    row["property_type"] = row["property_type"].strip() or "Khác"
    row["floors_missing"] = req.floors is None
    row["bedrooms_missing"] = req.bedrooms is None
    row["bathrooms_missing"] = req.bathrooms is None
    row["source_listing_id"] = "api_request"
    row["price_per_sqm"] = np.nan

    is_land = 1.0 if row["property_type"] == "Đất" else 0.0
    row["is_dat"] = is_land
    row["area_x_is_dat"] = row["area_m2"] * is_land
    row["median_district_price_m2"] = np.nan
    return pd.DataFrame([row]).replace({None: np.nan})


def _confidence_info(property_type: str) -> dict[str, Any]:
    policy = metadata.get("confidence_policy", DEFAULT_CONFIDENCE_POLICY)
    return policy.get(property_type, policy.get("Khác", DEFAULT_CONFIDENCE_POLICY["Khác"]))


def _format_vnd(value: float) -> str:
    return f"{value:,.0f} VND"


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok" if model is not None else "model_not_loaded",
        "model_run_id": metadata.get("run_id"),
    }


@app.get("/model-info")
def model_info() -> dict[str, Any]:
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")

    return {
        "model_file": loaded_model_path.name if loaded_model_path else None,
        "run_id": metadata.get("run_id"),
        "features": metadata.get("features", []),
        "metrics": metadata.get("metrics", {}),
        "feature_engineering": metadata.get("feature_engineering", {}),
    }


@app.post("/predict")
def predict(req: PredictionRequest) -> dict[str, Any]:
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")

    try:
        input_df = _prepare_input(req)
        predicted_price = float(np.expm1(model.predict(input_df)[0]))
        confidence = _confidence_info(input_df.loc[0, "property_type"])
        error_rate = float(confidence["expected_error_rate"])
        low_price = max(0.0, predicted_price * (1 - error_rate))
        high_price = predicted_price * (1 + error_rate)

        return {
            "predicted_price_vnd": predicted_price,
            "predicted_price_formatted": _format_vnd(predicted_price),
            "price_interval_vnd": {"low": low_price, "high": high_price},
            "price_interval_formatted": {"low": _format_vnd(low_price), "high": _format_vnd(high_price)},
            "confidence": confidence["confidence"],
            "expected_error_range": f"+/-{error_rate:.0%}",
            "metadata_used": metadata.get("run_id", "unknown"),
        }
    except Exception as exc:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=400, detail=f"Prediction failed: {exc}") from exc

