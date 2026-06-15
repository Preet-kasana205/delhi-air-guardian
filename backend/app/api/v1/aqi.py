from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.session import get_db
from app.models.aqi import AQIReading, Station
from app.schemas.aqi import AQIReadingOut, StationOut
from typing import List
from app.services.aqi_fetcher import fetch_and_store_all


router = APIRouter(prefix="/aqi", tags=["AQI"])

@router.get("/stations", response_model=List[StationOut])
def get_stations(db: Session = Depends(get_db)):
    return db.query(Station).filter(Station.is_active == True).all()

@router.get("/current", response_model=List[AQIReadingOut])
def get_current_aqi(db: Session = Depends(get_db)):
    # Latest reading per station using a subquery
    from sqlalchemy import func
    subq = (
        db.query(AQIReading.station_id, func.max(AQIReading.recorded_at).label("max_time"))
        .group_by(AQIReading.station_id)
        .subquery()
    )
    readings = (
        db.query(AQIReading)
        .join(subq, (AQIReading.station_id == subq.c.station_id) &
                    (AQIReading.recorded_at == subq.c.max_time))
        .all()
    )
    return readings

@router.get("/current/{station_id}", response_model=AQIReadingOut)
def get_station_current(station_id: str, db: Session = Depends(get_db)):
    reading = (
        db.query(AQIReading)
        .filter(AQIReading.station_id == station_id)
        .order_by(desc(AQIReading.recorded_at))
        .first()
    )
    if not reading:
        raise HTTPException(status_code=404, detail="No data for this station")
    return reading

@router.get("/history/{station_id}", response_model=List[AQIReadingOut])
def get_history(station_id: str, limit: int = 100, db: Session = Depends(get_db)):
    return (
        db.query(AQIReading)
        .filter(AQIReading.station_id == station_id)
        .order_by(desc(AQIReading.recorded_at))
        .limit(limit)
        .all()
    )

@router.post("/fetch-now")
def trigger_fetch(db: Session = Depends(get_db)):
    """Manually trigger AQI data fetch. Use for testing."""
    results = fetch_and_store_all(db)
    return {"message": "Fetch complete", **results}