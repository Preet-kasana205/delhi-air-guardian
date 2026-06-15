import httpx
from datetime import datetime
from sqlalchemy.orm import Session
from app.config import settings
from app.models.aqi import AQIReading
from app.services.health_advisor import get_aqi_category

# WAQI station IDs for Delhi (these are WAQI's internal IDs)
WAQI_STATION_MAP = {
    "delhi-anand-vihar":  "@7021",
    "delhi-ito":          "@7022",
    "delhi-punjabi-bagh": "@8681",
    "delhi-rk-puram":     "@7026",
    "delhi-mandir-marg":  "@7024",
    "delhi-dwarka":       "@11282",
}

BASE_URL = "https://api.waqi.info/feed"

def _parse_pollutant(data: dict, key: str) -> float | None:
    try:
        return float(data["iaqi"][key]["v"])
    except (KeyError, TypeError):
        return None

def fetch_station_aqi(station_id: str) -> dict | None:
    waqi_id = WAQI_STATION_MAP.get(station_id)
    if not waqi_id:
        return None

    url = f"{BASE_URL}/{waqi_id}/?token={settings.WAQI_API_TOKEN}"
    try:
        with httpx.Client(timeout=10) as client:
            response = client.get(url)
            response.raise_for_status()
            data = response.json()

        if data["status"] != "ok":
            print(f"⚠️  WAQI returned non-ok for {station_id}: {data}")
            return None

        d = data["data"]
        return {
            "aqi_value":   float(d["aqi"]),
            "category":    get_aqi_category(float(d["aqi"])),
            "pm25":        _parse_pollutant(d, "pm25"),
            "pm10":        _parse_pollutant(d, "pm10"),
            "o3":          _parse_pollutant(d, "o3"),
            "no2":         _parse_pollutant(d, "no2"),
            "co":          _parse_pollutant(d, "co"),
            "recorded_at": datetime.utcnow(),
        }
    except Exception as e:
        print(f"❌ Failed to fetch {station_id}: {e}")
        return None


def fetch_and_store_all(db: Session) -> dict:
    results = {"success": 0, "failed": 0}

    for station_id in WAQI_STATION_MAP:
        data = fetch_station_aqi(station_id)
        if not data:
            results["failed"] += 1
            continue

        reading = AQIReading(station_id=station_id, **data)
        db.add(reading)
        results["success"] += 1
        print(f"✅ {station_id}: AQI {data['aqi_value']} ({data['category']})")

    db.commit()
    print(f"\n📊 Done — {results['success']} success, {results['failed']} failed")
    return results