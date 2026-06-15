"""
Loads trained models and generates future AQI predictions.
"""
import os
import joblib
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.aqi import AQIReading
from app.services.health_advisor import get_aqi_category

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

_model_cache = {}  # loaded once, reused across requests


def load_model(station_id: str):
    if station_id in _model_cache:
        return _model_cache[station_id]

    path = os.path.join(MODEL_DIR, f"{station_id}.pkl")
    if not os.path.exists(path):
        return None

    bundle = joblib.load(path)
    _model_cache[station_id] = bundle
    return bundle


def predict_next_24h(db: Session, station_id: str) -> list[dict]:
    bundle = load_model(station_id)
    if bundle is None:
        return []

    model = bundle["model"]
    feature_cols = bundle["features"]

    # Get recent readings to compute lag features
    recent = (
        db.query(AQIReading)
        .filter(AQIReading.station_id == station_id)
        .order_by(AQIReading.recorded_at.desc())
        .limit(30)
        .all()
    )
    if len(recent) < 24:
        return []

    recent = sorted(recent, key=lambda r: r.recorded_at)
    history = {r.recorded_at: r.aqi_value for r in recent}
    history_values = [r.aqi_value for r in recent]

    predictions = []
    now = datetime.utcnow()

    # Predict iteratively — each prediction becomes input for the next
    rolling_window = history_values[-6:]

    for i in range(1, 25):  # next 24 hours
        future_time = now + timedelta(hours=i)

        lag_1h = predictions[-1]["predicted_aqi"] if predictions else history_values[-1]
        lag_24h_idx = -24 + i - 1
        lag_24h = history_values[lag_24h_idx] if abs(lag_24h_idx) <= len(history_values) else history_values[0]

        rolling_avg = sum(rolling_window) / len(rolling_window)

        features = pd.DataFrame([{
            "hour": future_time.hour,
            "day_of_week": future_time.weekday(),
            "month": future_time.month,
            "aqi_lag_1h": lag_1h,
            "aqi_lag_24h": lag_24h,
            "aqi_rolling_6h": rolling_avg,
        }])[feature_cols]

        pred_aqi = float(model.predict(features)[0])
        pred_aqi = max(0, min(500, pred_aqi))  # clamp to valid range

        predictions.append({
            "predicted_for": future_time,
            "predicted_aqi": round(pred_aqi, 1),
            "predicted_category": get_aqi_category(pred_aqi),
            "confidence_score": _estimate_confidence(i),
        })

        rolling_window = rolling_window[1:] + [pred_aqi]

    return predictions


def _estimate_confidence(hours_ahead: int) -> float:
    """Confidence decreases the further into the future we predict."""
    return round(max(0.5, 1.0 - (hours_ahead * 0.02)), 2)