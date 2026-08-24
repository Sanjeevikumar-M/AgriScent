import os
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "AgriScent AI + IoT VOC Platform"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "agriscent_super_secret_symposium_key_2026"
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./agriscent.db")
    
    # MQTT
    MQTT_BROKER_HOST: str = os.getenv("MQTT_BROKER_HOST", "localhost")
    MQTT_BROKER_PORT: int = int(os.getenv("MQTT_BROKER_PORT", 1883))
    MQTT_CLIENT_ID: str = "agriscent_backend_service"
    
    # Risk Engine
    STRESS_CONFIRMATION_WINDOWS: int = 3
    ANOMALY_PERSISTENCE_THRESHOLD: float = 0.75
    ALERT_COOLDOWN_SECONDS: int = 300
    
    # Model
    ACTIVE_MODEL_VERSION: str = "rf-v1.0"
    MODEL_REGISTRY_DIR: str = "ml/models/production"
    
    class Config:
        case_sensitive = True

settings = Settings()
