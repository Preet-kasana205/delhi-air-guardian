from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import uuid

class StationOut(BaseModel):
    id: str
    name: str
    city: str
    latitude: Optional[float]
    longitude: Optional[float]

    class Config:
        from_attributes = True

class AQIReadingOut(BaseModel):
    id: uuid.UUID
    station_id: str
    aqi_value: float
    category: Optional[str]
    pm25: Optional[float]
    pm10: Optional[float]
    recorded_at: datetime

    class Config:
        from_attributes = True