from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.aqi import Station
from app.schemas.analytics import TrendPoint, DailySummary, WorstHour, StationStats
from app.services import analytics

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/trends/{station_id}", response_model=List[TrendPoint])
def trends(station_id: str, hours: int = 24, db: Session = Depends(get_db)):
    readings = analytics.get_trends(db, station_id, hours)
    if not readings:
        raise HTTPException(status_code=404, detail="No data found for this station")
    return readings


@router.get("/summary/{station_id}", response_model=List[DailySummary])
def daily_summary(station_id: str, days: int = 7, db: Session = Depends(get_db)):
    summaries = analytics.get_daily_summary(db, station_id, days)
    if not summaries:
        raise HTTPException(status_code=404, detail="No data found for this station")
    return summaries


@router.get("/worst-hours/{station_id}", response_model=List[WorstHour])
def worst_hours(station_id: str, days: int = 30, db: Session = Depends(get_db)):
    return analytics.get_worst_hours(db, station_id, days)


@router.get("/stats", response_model=List[StationStats])
def all_station_stats(db: Session = Depends(get_db)):
    """Dashboard overview — current + 24h + 7d AQI for every station."""
    stations = db.query(Station).filter(Station.is_active == True).all()
    return [analytics.get_station_stats(db, s) for s in stations]


@router.get("/stats/{station_id}", response_model=StationStats)
def station_stats(station_id: str, db: Session = Depends(get_db)):
    station = db.query(Station).filter(Station.id == station_id).first()
    if not station:
        raise HTTPException(status_code=404, detail="Station not found")
    return analytics.get_station_stats(db, station)