from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class AlertSeverityEnum(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class AlertStatusEnum(str, Enum):
    OPEN = "OPEN"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"

class AlertTypeEnum(str, Enum):
    VOC_ANOMALY = "VOC_ANOMALY"
    HIGH_STRESS_RISK = "HIGH_STRESS_RISK"
    SENSOR_DRIFT = "SENSOR_DRIFT"
    DEVICE_OFFLINE = "DEVICE_OFFLINE"
    LOW_BATTERY = "LOW_BATTERY"

class AlertCreate(BaseModel):
    device_id: str
    alert_type: AlertTypeEnum
    severity: AlertSeverityEnum
    title: str
    message: str
    prediction_id: Optional[int] = None
    status: AlertStatusEnum = AlertStatusEnum.OPEN

class AlertUpdate(BaseModel):
    status: AlertStatusEnum
    acknowledged_by: Optional[str] = None
    notes: Optional[str] = None

class AlertResponse(AlertCreate):
    id: int
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
