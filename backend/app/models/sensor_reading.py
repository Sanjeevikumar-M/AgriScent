from sqlalchemy import Column, Integer, Float, String, DateTime, Enum as SQLEnum, ForeignKey
from datetime import datetime
import enum
from backend.app.db.database import Base

class DataSource(str, enum.Enum):
    SIMULATED = "SIMULATED"
    LABORATORY = "LABORATORY"
    FIELD = "FIELD"

class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(64), index=True, nullable=False)
    sample_id = Column(String(64), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # VOC Sensor Array (PPM / raw response)
    mq3 = Column(Float, nullable=False)
    mq135 = Column(Float, nullable=False)
    mq136 = Column(Float, nullable=False)
    mq7 = Column(Float, nullable=False)
    mq138 = Column(Float, nullable=False)
    
    # Environmental Sensors
    temperature = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    soil_moisture = Column(Float, nullable=False)
    light_intensity = Column(Float, nullable=False)
    
    # Telemetry metadata
    battery_voltage = Column(Float, default=3.7)
    signal_quality = Column(Integer, default=-65)
    firmware_version = Column(String(32), default="v1.2.0")
    data_source = Column(SQLEnum(DataSource), default=DataSource.SIMULATED, index=True)
    experiment_id = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
