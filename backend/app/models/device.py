from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from datetime import datetime
import enum
from backend.app.db.database import Base

class DeviceStatus(str, enum.Enum):
    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    MAINTENANCE = "MAINTENANCE"
    CALIBRATING = "CALIBRATING"

class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    crop = Column(String(64), default="Tomato")
    location = Column(String(128), default="Experimental Field A")
    status = Column(SQLEnum(DeviceStatus), default=DeviceStatus.ONLINE)
    firmware_version = Column(String(32), default="v1.2.0")
    last_seen = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
