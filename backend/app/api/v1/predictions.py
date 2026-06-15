from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.predictions import PredictionOut
from app.ml.predict import predict_next_24h

router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.get("/{station_id}", response_model=List[PredictionOut])
def get_predictions(station_id: str, db: Session = Depends(get_db)):
    predictions = predict_next_24h(db, station_id)
    if not predictions:
        raise HTTPException(
            status_code=404,
            detail="No model found or insufficient data for this station"
        )
    return predictions