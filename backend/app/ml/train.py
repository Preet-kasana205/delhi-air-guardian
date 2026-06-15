"""
Trains an AQI prediction model per station using historical data.
Run with: uv run python -m app.ml.train
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import os

from app.db.session import SessionLocal
from app.models.aqi import AQIReading, Station

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODEL_DIR, exist_ok=True)


def load_readings(db, station_id: str) -> pd.DataFrame:
    """Load all readings for a station into a DataFrame, sorted by time."""
    readings = (
        db.query(AQIReading)
        .filter(AQIReading.station_id == station_id)
        .order_by(AQIReading.recorded_at.asc())
        .all()
    )
    df = pd.DataFrame([{
        "recorded_at": r.recorded_at,
        "aqi_value": r.aqi_value,
    } for r in readings])
    return df


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Turn raw timestamps into ML-friendly features."""
    df = df.copy()
    df["recorded_at"] = pd.to_datetime(df["recorded_at"])
    df = df.set_index("recorded_at").sort_index()

    # Time-based features
    df["hour"] = df.index.hour
    df["day_of_week"] = df.index.dayofweek
    df["month"] = df.index.month

    # Lag features — "what was AQI N hours ago?"
    df["aqi_lag_1h"] = df["aqi_value"].shift(1)
    df["aqi_lag_24h"] = df["aqi_value"].shift(24)

    # Rolling average — smooths out noise
    df["aqi_rolling_6h"] = df["aqi_value"].rolling(window=6).mean()

    # Drop rows where lag features are NaN (first 24 hours of data)
    df = df.dropna()

    return df


def train_model_for_station(station_id: str):
    db = SessionLocal()
    try:
        df = load_readings(db, station_id)
        if len(df) < 100:
            print(f"⚠️  {station_id}: only {len(df)} readings, skipping (need ≥100)")
            return None

        df = build_features(df)

        feature_cols = ["hour", "day_of_week", "month", "aqi_lag_1h", "aqi_lag_24h", "aqi_rolling_6h"]
        X = df[feature_cols]
        y = df["aqi_value"]

        # Time-aware split: train on older data, test on newer (no shuffling!)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        model.fit(X_train, y_train)

        preds = model.predict(X_test)
        mae = mean_absolute_error(y_test, preds)
        r2 = r2_score(y_test, preds)

        print(f"✅ {station_id}: MAE={mae:.2f}, R²={r2:.3f}, trained on {len(X_train)} rows")

        # Save model + feature columns together
        model_path = os.path.join(MODEL_DIR, f"{station_id}.pkl")
        joblib.dump({"model": model, "features": feature_cols}, model_path)

        return {"station_id": station_id, "mae": mae, "r2": r2, "samples": len(df)}

    finally:
        db.close()


def train_all():
    db = SessionLocal()
    try:
        stations = db.query(Station).filter(Station.is_active == True).all()
    finally:
        db.close()

    results = []
    for station in stations:
        result = train_model_for_station(station.id)
        if result:
            results.append(result)

    print(f"\n📊 Trained {len(results)} models")
    return results


if __name__ == "__main__":
    train_all()