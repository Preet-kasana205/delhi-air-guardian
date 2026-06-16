from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message: str
    station_id: Optional[str] = "delhi-anand-vihar"  # default station

class ChatResponse(BaseModel):
    reply: str
    intent: str
    aqi_value: Optional[float] = None
    category: Optional[str] = None