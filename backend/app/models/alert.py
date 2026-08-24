from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
from backend.app.db.database import Base

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(64), index=True, nullable=False)
    alert_type = Column(String(64), nullable=False, index=True) # VOC_ANOMALY, HIGH_STRESS_RISK, SENSOR_DRIFT, etc.
    severity = Column(String(32), nullable=False) # INFO, WARNING, HIGH, CRITICAL
    title = Column(String(256), nullable=False)
    message = Column(String(512), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=True)
    status = Column(String(32), default="OPEN", index=True) # OPEN, ACKNOWLEDGED, RESOLVED
    acknowledged_by = Column(String(128), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
