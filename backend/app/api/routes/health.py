from fastapi import APIRouter
from datetime import datetime
from backend.app.services.mqtt_service import mqtt_service

router = APIRouter()

@router.get("/health")
def get_health_status():
    return {
        "status": "healthy",
        "service": "AgriScent AI + IoT Backend",
        "timestamp": datetime.utcnow().isoformat(),
        "mqtt_connected": mqtt_service.is_connected,
        "version": "1.2.0"
    }
