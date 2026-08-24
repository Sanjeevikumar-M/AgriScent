from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.app.db.database import get_db
from backend.app.models.sensor_reading import SensorReading
from backend.app.models.prediction import Prediction
from backend.app.models.alert import Alert
from backend.app.models.device import Device

router = APIRouter()

@router.get("/statistics")
def get_system_statistics(db: Session = Depends(get_db)):
    total_readings = db.query(func.count(SensorReading.id)).scalar() or 0
    total_devices = db.query(func.count(Device.id)).scalar() or 0
    total_predictions = db.query(func.count(Prediction.id)).scalar() or 0
    open_alerts = db.query(func.count(Alert.id)).filter(Alert.status == "OPEN").scalar() or 0

    latest_pred = db.query(Prediction).order_by(Prediction.timestamp.desc()).first()

    return {
        "total_sensor_readings": total_readings,
        "total_devices": total_devices,
        "total_predictions": total_predictions,
        "open_alerts": open_alerts,
        "latest_condition": latest_pred.prediction if latest_pred else "healthy",
        "latest_risk_level": latest_pred.risk_level if latest_pred else "LOW"
    }
