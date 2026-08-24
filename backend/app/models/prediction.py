from sqlalchemy import Column, Integer, Float, String, DateTime, JSON, ForeignKey
from datetime import datetime
from backend.app.db.database import Base

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(64), index=True, nullable=False)
    sensor_reading_id = Column(Integer, ForeignKey("sensor_readings.id"), nullable=True)
    prediction = Column(String(64), nullable=False, index=True)
    confidence = Column(Float, nullable=False)
    risk_level = Column(String(32), nullable=False, index=True) # LOW, MEDIUM, HIGH, CRITICAL
    model_version = Column(String(64), nullable=False)
    probabilities = Column(JSON, nullable=False)
    top_features = Column(JSON, nullable=False)
    data_source = Column(String(32), default="SIMULATED")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
