from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.db.database import get_db
from backend.app.models.sensor_reading import SensorReading
from backend.app.schemas.sensor import SensorReadingResponse, SensorReadingCreate
from backend.app.services.sensor_service import sensor_service

from backend.app.services.mqtt_service import mqtt_service

router = APIRouter()

@router.post("/sensors/telemetry")
def post_sensor_telemetry(reading: SensorReadingCreate):
    packet = mqtt_service.process_telemetry(reading.dict())
    return {"status": "success", "packet": packet}

@router.get("/sensors/latest", response_model=List[SensorReadingResponse])
def get_latest_sensor_readings(
    device_id: Optional[str] = None, 
    limit: int = Query(default=20, le=100), 
    db: Session = Depends(get_db)
):
    query = db.query(SensorReading)
    if device_id:
        query = query.filter(SensorReading.device_id == device_id)
    return query.order_by(SensorReading.timestamp.desc()).limit(limit).all()

@router.get("/sensors/history", response_model=List[SensorReadingResponse])
def get_sensor_history(
    device_id: str, 
    limit: int = Query(default=100, le=500), 
    db: Session = Depends(get_db)
):
    return sensor_service.get_device_history(db, device_id, limit=limit)
