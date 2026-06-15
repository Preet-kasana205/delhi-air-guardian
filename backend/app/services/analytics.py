from datetime import datetime, timedelta
from sqlalchemy import func, extract
from sqlalchemy.orm import Session
from app.models.aqi import AQIReading, Station


def get_trends(db: Session, station_id: str, hours: int = 24):
    """Returns AQI readings for the last N hours — used for line charts."""
    since = datetime.utcnow() - timedelta(hours=hours)
    return (
        db.query(AQIReading)
        .filter(AQIReading.station_id == station_id, AQIReading.recorded_at >= since)
        .order_by(AQIReading.recorded_at.asc())
        .all()
    )


def get_daily_summary(db: Session, station_id: str, days: int = 7):
    """Groups readings by calendar day, returns min/max/avg AQI per day."""
    since = datetime.utcnow() - timedelta(days=days)

    results = (
        db.query(
            func.date(AQIReading.recorded_at).label("date"),
            func.avg(AQIReading.aqi_value).label("avg_aqi"),
            func.min(AQIReading.aqi_value).label("min_aqi"),
            func.max(AQIReading.aqi_value).label("max_aqi"),
        )
        .filter(AQIReading.station_id == station_id, AQIReading.recorded_at >= since)
        .group_by(func.date(AQIReading.recorded_at))
        .order_by(func.date(AQIReading.recorded_at))
        .all()
    )

    from app.services.health_advisor import get_aqi_category
    summaries = []
    for row in results:
        summaries.append({
            "date": row.date,
            "station_id": station_id,
            "avg_aqi": round(row.avg_aqi, 1),
            "min_aqi": row.min_aqi,
            "max_aqi": row.max_aqi,
            "dominant_category": get_aqi_category(row.avg_aqi),
        })
    return summaries


def get_worst_hours(db: Session, station_id: str, days: int = 30):
    """Which hour-of-day (0-23) historically has the worst AQI? Useful for 'avoid going out at X time' tips."""
    since = datetime.utcnow() - timedelta(days=days)

    results = (
        db.query(
            extract("hour", AQIReading.recorded_at).label("hour"),
            func.avg(AQIReading.aqi_value).label("avg_aqi"),
        )
        .filter(AQIReading.station_id == station_id, AQIReading.recorded_at >= since)
        .group_by(extract("hour", AQIReading.recorded_at))
        .order_by(func.avg(AQIReading.aqi_value).desc())
        .all()
    )
    return [{"hour": int(row.hour), "avg_aqi": round(row.avg_aqi, 1)} for row in results]


def get_station_stats(db: Session, station: Station):
    """Combines current AQI + 24h avg + 7d avg for a single station — used for dashboard cards."""
    from app.services.health_advisor import get_aqi_category

    latest = (
        db.query(AQIReading)
        .filter(AQIReading.station_id == station.id)
        .order_by(AQIReading.recorded_at.desc())
        .first()
    )

    since_24h = datetime.utcnow() - timedelta(hours=24)
    since_7d = datetime.utcnow() - timedelta(days=7)

    avg_24h = (
        db.query(func.avg(AQIReading.aqi_value))
        .filter(AQIReading.station_id == station.id, AQIReading.recorded_at >= since_24h)
        .scalar()
    )
    avg_7d = (
        db.query(func.avg(AQIReading.aqi_value))
        .filter(AQIReading.station_id == station.id, AQIReading.recorded_at >= since_7d)
        .scalar()
    )

    return {
        "station_id": station.id,
        "station_name": station.name,
        "current_aqi": latest.aqi_value if latest else None,
        "avg_aqi_24h": round(avg_24h, 1) if avg_24h else None,
        "avg_aqi_7d": round(avg_7d, 1) if avg_7d else None,
        "category": get_aqi_category(latest.aqi_value) if latest else None,
    }