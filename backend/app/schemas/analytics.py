from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional

class TrendPoint(BaseModel):
    recorded_at: datetime
    aqi_value: float
    pm25: Optional[float]
    pm10: Optional[float]

class DailySummary(BaseModel):
    date: date
    station_id: str
    avg_aqi: float
    min_aqi: float
    max_aqi: float
    dominant_category: str

class WorstHour(BaseModel):
    hour: int
    avg_aqi: float

class StationStats(BaseModel):
    station_id: str
    station_name: str
    current_aqi: Optional[float]
    avg_aqi_24h: Optional[float]
    avg_aqi_7d: Optional[float]
    category: Optional[str]