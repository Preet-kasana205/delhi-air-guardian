from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.aqi import AQIReading
from app.schemas.health import HealthAdvisoryOut, AQICategoryInfo
from app.services.health_advisor import get_health_advisory

router = APIRouter(prefix="/health", tags=["Health Advisory"])


@router.get("/advisory/{station_id}", response_model=HealthAdvisoryOut)
def get_advisory(station_id: str, db: Session = Depends(get_db)):
    latest = (
        db.query(AQIReading)
        .filter(AQIReading.station_id == station_id)
        .order_by(AQIReading.recorded_at.desc())
        .first()
    )
    if not latest:
        raise HTTPException(status_code=404, detail="No data for this station")

    advisory = get_health_advisory(latest.aqi_value)
    return {
        "station_id": station_id,
        "aqi_value": latest.aqi_value,
        **advisory,
    }


@router.get("/categories", response_model=List[AQICategoryInfo])
def get_categories():
    """Static reference data — AQI category definitions for frontend legends."""
    return [
        {"category": "Good", "range": "0-50", "message": "Air quality is good. Enjoy outdoor activities.", "color": "#00e400"},
        {"category": "Moderate", "range": "51-100", "message": "Acceptable; sensitive groups should watch for symptoms.", "color": "#ffff00"},
        {"category": "Unhealthy for Sensitive Groups", "range": "101-150", "message": "Sensitive groups should reduce prolonged outdoor exertion.", "color": "#ff7e00"},
        {"category": "Unhealthy", "range": "151-200", "message": "Everyone may experience health effects.", "color": "#ff0000"},
        {"category": "Very Unhealthy", "range": "201-300", "message": "Health alert: serious effects for everyone.", "color": "#8f3f97"},
        {"category": "Hazardous", "range": "301-500", "message": "Emergency conditions affecting entire population.", "color": "#7e0023"},
    ]