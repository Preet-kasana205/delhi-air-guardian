from pydantic import BaseModel
from typing import List

class HealthAdvisoryOut(BaseModel):
    station_id: str
    aqi_value: float
    category: str
    message: str
    color: str
    precautions: List[str]

class AQICategoryInfo(BaseModel):
    category: str
    range: str
    message: str
    color: str