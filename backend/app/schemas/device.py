from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class DeviceStatusEnum(str, Enum):
    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    MAINTENANCE = "MAINTENANCE"
    CALIBRATING = "CALIBRATING"

class DeviceCreate(BaseModel):
    device_id: str = Field(..., example="AGRI-ESP32-001")
    name: str = Field(..., example="Plot-A Sentinel Node")
    crop: str = Field(default="Tomato", example="Tomato")
    location: str = Field(default="Experimental Field A", example="Experimental Field A")
    firmware_version: str = Field(default="v1.2.0")

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    crop: Optional[str] = None
    location: Optional[str] = None
    status: Optional[DeviceStatusEnum] = None

class DeviceResponse(DeviceCreate):
    id: int
    status: DeviceStatusEnum
    last_seen: datetime
    created_at: datetime

    class Config:
        from_attributes = True
