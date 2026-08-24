from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.db.database import get_db
from backend.app.models.prediction import Prediction
from backend.app.schemas.prediction import PredictionResponse

router = APIRouter()

@router.get("/predictions/latest", response_model=Optional[PredictionResponse])
def get_latest_prediction(device_id: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Prediction)
    if device_id:
        query = query.filter(Prediction.device_id == device_id)
    return query.order_by(Prediction.timestamp.desc()).first()

@router.get("/predictions/history", response_model=List[PredictionResponse])
def get_prediction_history(
    device_id: Optional[str] = None, 
    limit: int = Query(default=50, le=200), 
    db: Session = Depends(get_db)
):
    query = db.query(Prediction)
    if device_id:
        query = query.filter(Prediction.device_id == device_id)
    return query.order_by(Prediction.timestamp.desc()).limit(limit).all()
