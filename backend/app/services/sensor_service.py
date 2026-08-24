from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from backend.app.models.sensor_reading import SensorReading
from backend.app.models.device import Device, DeviceStatus
from backend.app.schemas.sensor import SensorReadingCreate
from backend.app.core.logging import logger

class SensorService:
    """Manages sensor data persistence, device registration update, and sensor statistics."""

    def save_sensor_reading(self, db: Session, payload: SensorReadingCreate) -> SensorReading:
        """Stores sensor reading and updates device state/last_seen."""
        # 1. Update or create device
        device = db.query(Device).filter(Device.device_id == payload.device_id).first()
        if not device:
            device = Device(
                device_id=payload.device_id,
                name=f"Device {payload.device_id}",
                status=DeviceStatus.ONLINE,
                firmware_version=payload.firmware_version,
                last_seen=datetime.utcnow()
            )
            db.add(device)
        else:
            device.last_seen = datetime.utcnow()
            device.status = DeviceStatus.ONLINE
            device.firmware_version = payload.firmware_version

        # 2. Store sensor telemetry reading
        reading = SensorReading(
            device_id=payload.device_id,
            sample_id=payload.sample_id,
            timestamp=payload.timestamp or datetime.utcnow(),
            mq3=payload.sensors.mq3,
            mq135=payload.sensors.mq135,
            mq136=payload.sensors.mq136,
            mq7=payload.sensors.mq7,
            mq138=payload.sensors.mq138,
            temperature=payload.environment.temperature,
            humidity=payload.environment.humidity,
            soil_moisture=payload.environment.soil_moisture,
            light_intensity=payload.environment.light_intensity,
            battery_voltage=payload.battery_voltage,
            signal_quality=payload.signal_quality,
            firmware_version=payload.firmware_version,
            data_source=payload.data_source.value if hasattr(payload.data_source, 'value') else str(payload.data_source),
            experiment_id=payload.experiment_id
        )

        db.add(reading)
        db.commit()
        db.refresh(reading)
        return reading

    def get_latest_readings(self, db: Session, limit: int = 50) -> List[SensorReading]:
        return db.query(SensorReading).order_by(SensorReading.timestamp.desc()).limit(limit).all()

    def get_device_history(self, db: Session, device_id: str, limit: int = 100) -> List[SensorReading]:
        return db.query(SensorReading).filter(
            SensorReading.device_id == device_id
        ).order_by(SensorReading.timestamp.desc()).limit(limit).all()

sensor_service = SensorService()
