from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict
from datetime import datetime
from enum import Enum

class DataSourceEnum(str, Enum):
    SIMULATED = "SIMULATED"
    LABORATORY = "LABORATORY"
    FIELD = "FIELD"

class VOCSensors(BaseModel):
    mq3: float = Field(..., description="MQ-3 Alcohol / VOC Sensor reading (ppm)")
    mq135: float = Field(..., description="MQ-135 Air Quality / CO2 Sensor reading (ppm)")
    mq136: float = Field(..., description="MQ-136 H2S Sensor reading (ppm)")
    mq7: float = Field(..., description="MQ-7 Carbon Monoxide Sensor reading (ppm)")
    mq138: float = Field(..., description="MQ-138 Organic Solvents Sensor reading (ppm)")

class EnvironmentalData(BaseModel):
    temperature: float = Field(..., description="Ambient temperature in °C")
    humidity: float = Field(..., description="Relative humidity in %")
    soil_moisture: float = Field(..., description="Soil moisture in %")
    light_intensity: float = Field(..., description="Light intensity in Lux")

    @field_validator('temperature')
    def validate_temperature(cls, v):
        if v < -20.0 or v > 80.0:
            raise ValueError(f"Temperature reading {v}°C out of valid physical bounds (-20 to 80°C)")
        return round(v, 2)

    @field_validator('humidity')
    def validate_humidity(cls, v):
        if v < 0.0 or v > 100.0:
            raise ValueError(f"Humidity reading {v}% out of valid bounds (0 to 100%)")
        return round(v, 2)

    @field_validator('soil_moisture')
    def validate_soil_moisture(cls, v):
        if v < 0.0 or v > 100.0:
            raise ValueError(f"Soil moisture reading {v}% out of valid bounds (0 to 100%)")
        return round(v, 2)

    @field_validator('light_intensity')
    def validate_light(cls, v):
        if v < 0.0 or v > 120000.0:
            raise ValueError(f"Light intensity reading {v} lux out of valid bounds")
        return round(v, 2)

class SensorReadingCreate(BaseModel):
    device_id: str = Field(..., example="AGRI-ESP32-001")
    timestamp: Optional[datetime] = Field(default_factory=datetime.utcnow)
    sample_id: Optional[str] = None
    sensors: VOCSensors
    environment: EnvironmentalData
    data_source: DataSourceEnum = DataSourceEnum.SIMULATED
    battery_voltage: float = Field(default=3.7, description="Device battery level in Volts")
    signal_quality: int = Field(default=-65, description="RSSI signal strength in dBm")
    firmware_version: str = Field(default="v1.2.0")
    experiment_id: Optional[str] = None

class SensorReadingResponse(SensorReadingCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class SensorStatistics(BaseModel):
    total_readings: int
    active_devices: int
    data_source_breakdown: Dict[str, int]
    avg_temperature: float
    avg_humidity: float
