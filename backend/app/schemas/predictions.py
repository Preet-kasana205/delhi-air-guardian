from pydantic import BaseModel
from datetime import datetime

class PredictionOut(BaseModel):
    predicted_for: datetime
    predicted_aqi: float
    predicted_category: str
    confidence_score: float