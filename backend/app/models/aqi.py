import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base

class Station(Base):
    __tablename__ = "stations"

    id         = Column(String, primary_key=True)
    name       = Column(String, nullable=False)
    city       = Column(String, default="Delhi")
    latitude   = Column(Float)
    longitude  = Column(Float)
    is_active  = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AQIReading(Base):
    __tablename__ = "aqi_readings"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    station_id  = Column(String, ForeignKey("stations.id"), nullable=False)
    aqi_value   = Column(Float, nullable=False)
    category    = Column(String)          # Good / Moderate / Unhealthy etc.
    pm25        = Column(Float)
    pm10        = Column(Float)
    o3          = Column(Float)
    no2         = Column(Float)
    co          = Column(Float)
    recorded_at = Column(DateTime, nullable=False)
    created_at  = Column(DateTime, default=datetime.utcnow)


class AQIPrediction(Base):
    __tablename__ = "aqi_predictions"

    id                 = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    station_id         = Column(String, ForeignKey("stations.id"), nullable=False)
    predicted_aqi      = Column(Float, nullable=False)
    predicted_category = Column(String)
    predicted_for      = Column(DateTime, nullable=False)
    confidence_score   = Column(Float)
    created_at         = Column(DateTime, default=datetime.utcnow)


class Alert(Base):
    __tablename__ = "alerts"

    id            = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    station_id    = Column(String, ForeignKey("stations.id"), nullable=False)
    alert_type    = Column(String)        # HAZARDOUS / VERY_UNHEALTHY etc.
    trigger_value = Column(Float)
    message       = Column(String)
    is_sent       = Column(Boolean, default=False)
    triggered_at  = Column(DateTime, default=datetime.utcnow)