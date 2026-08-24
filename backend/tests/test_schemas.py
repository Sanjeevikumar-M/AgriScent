import pytest
from pydantic import ValidationError
from backend.app.schemas.sensor import SensorReadingCreate, VOCSensors, EnvironmentalData, DataSourceEnum

def test_valid_sensor_reading_schema():
    payload = {
        "device_id": "AGRI-ESP32-001",
        "sensors": {
            "mq3": 210.5,
            "mq135": 145.2,
            "mq136": 180.0,
            "mq7": 120.0,
            "mq138": 165.0
        },
        "environment": {
            "temperature": 26.5,
            "humidity": 60.0,
            "soil_moisture": 45.0,
            "light_intensity": 800.0
        },
        "data_source": "SIMULATED"
    }

    reading = SensorReadingCreate(**payload)
    assert reading.device_id == "AGRI-ESP32-001"
    assert reading.environment.temperature == 26.5
    assert reading.data_source == DataSourceEnum.SIMULATED

def test_reject_impossible_temperature():
    with pytest.raises(ValidationError):
        EnvironmentalData(temperature=95.0, humidity=50.0, soil_moisture=40.0, light_intensity=500.0)

def test_reject_impossible_humidity():
    with pytest.raises(ValidationError):
        EnvironmentalData(temperature=25.0, humidity=120.0, soil_moisture=40.0, light_intensity=500.0)

def test_reject_impossible_soil_moisture():
    with pytest.raises(ValidationError):
        EnvironmentalData(temperature=25.0, humidity=50.0, soil_moisture=-10.0, light_intensity=500.0)
