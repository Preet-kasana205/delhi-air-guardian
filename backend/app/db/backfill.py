"""
Generates realistic historical AQI data for Delhi stations.
Used to give the ML model enough data to train on.
Based on real Delhi AQI patterns: higher in winter/morning, lower in monsoon/afternoon.
"""
import random
from datetime import datetime, timedelta
from app.db.session import SessionLocal
from app.models.aqi import AQIReading, Station
from app.services.health_advisor import get_aqi_category

# Base AQI by month (rough real-world Delhi seasonal pattern)
MONTHLY_BASE_AQI = {
    1: 320, 2: 250, 3: 180, 4: 160, 5: 180,
    6: 170, 7: 110, 8: 90,  9: 100, 10: 200,
    11: 350, 12: 380,
}

# Hourly multiplier (mornings/nights worse due to inversion, afternoons better)
HOURLY_MULTIPLIER = {
    0: 1.1, 1: 1.15, 2: 1.15, 3: 1.1, 4: 1.05, 5: 1.0,
    6: 1.1, 7: 1.2, 8: 1.25, 9: 1.1, 10: 0.95, 11: 0.85,
    12: 0.8, 13: 0.75, 14: 0.75, 15: 0.8, 16: 0.9, 17: 1.0,
    18: 1.15, 19: 1.25, 20: 1.2, 21: 1.15, 22: 1.1, 23: 1.1,
}

def generate_reading(station_id: str, timestamp: datetime) -> dict:
    base = MONTHLY_BASE_AQI[timestamp.month]
    hourly_mult = HOURLY_MULTIPLIER[timestamp.hour]
    noise = random.uniform(0.85, 1.15)

    aqi = base * hourly_mult * noise
    aqi = max(15, min(500, aqi))  # clamp to valid AQI range

    # Derive pollutants roughly correlated with AQI
    pm25 = aqi * random.uniform(0.55, 0.75)
    pm10 = pm25 * random.uniform(1.3, 1.8)
    o3 = random.uniform(10, 60)
    no2 = random.uniform(15, 80)
    co = random.uniform(0.4, 2.5)

    return {
        "station_id": station_id,
        "aqi_value": round(aqi, 1),
        "category": get_aqi_category(aqi),
        "pm25": round(pm25, 1),
        "pm10": round(pm10, 1),
        "o3": round(o3, 1),
        "no2": round(no2, 1),
        "co": round(co, 2),
        "recorded_at": timestamp,
    }


def backfill(days: int = 60, interval_hours: int = 1):
    db = SessionLocal()
    try:
        stations = db.query(Station).filter(Station.is_active == True).all()
        if not stations:
            print("❌ No stations found. Run seed.py first.")
            return

        now = datetime.utcnow()
        start = now - timedelta(days=days)

        total_inserted = 0
        for station in stations:
            current = start
            batch = []
            while current < now:
                batch.append(AQIReading(**generate_reading(station.id, current)))
                current += timedelta(hours=interval_hours)

            db.bulk_save_objects(batch)
            total_inserted += len(batch)
            print(f"✅ {station.id}: {len(batch)} readings generated")

        db.commit()
        print(f"\n📊 Total: {total_inserted} historical readings inserted across {len(stations)} stations")
    finally:
        db.close()


if __name__ == "__main__":
    backfill(days=60, interval_hours=1)