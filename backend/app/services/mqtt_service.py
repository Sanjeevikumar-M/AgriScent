import json
import threading
import paho.mqtt.client as mqtt
from typing import Callable, Optional, Dict, Any
from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.db.database import SessionLocal
from backend.app.schemas.sensor import SensorReadingCreate
from backend.app.services.sensor_service import sensor_service
from backend.app.services.prediction_service import prediction_service
from backend.app.services.alert_service import alert_service

class MQTTService:
    """MQTT Client Service handling topic subscription, payload validation, and event dispatch."""

    def __init__(self):
        self.client = mqtt.Client(client_id=settings.MQTT_CLIENT_ID, clean_session=True)
        self.is_connected = False
        self.broadcast_callback: Optional[Callable[[Dict[str, Any]], None]] = None
        self._setup_callbacks()

    def _setup_callbacks(self):
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

    def register_broadcast_callback(self, callback: Callable[[Dict[str, Any]], None]):
        self.broadcast_callback = callback

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.is_connected = True
            logger.info("Connected to Mosquitto MQTT Broker!")
            self.client.subscribe("agriscent/device/+/telemetry")
            self.client.subscribe("agriscent/device/+/status")
        else:
            logger.error(f"MQTT connection failed with code {rc}")

    def _on_disconnect(self, client, userdata, rc):
        self.is_connected = False
        logger.warning(f"MQTT Disconnected (code {rc}). Attempting auto-reconnect...")

    def connect(self):
        """Starts asynchronous MQTT loop in a background daemon thread."""
        try:
            logger.info(f"Connecting to MQTT Broker at {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}...")
            self.client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=60)
            self.client.loop_start()
        except Exception as e:
            logger.info(f"MQTT Broker not reachable at {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}. HTTP REST telemetry fallback enabled.")

    def process_telemetry(self, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Processes raw telemetry data through DB, ML inference, Alerting, and WebSocket broadcast."""
        db = SessionLocal()
        try:
            sensor_data = SensorReadingCreate(**data)
            db_reading = sensor_service.save_sensor_reading(db, sensor_data)
            prediction = prediction_service.process_and_predict(
                db=db,
                device_id=sensor_data.device_id,
                sensors=sensor_data.sensors.dict(),
                environment=sensor_data.environment.dict(),
                sensor_reading_id=db_reading.id,
                data_source=sensor_data.data_source.value
            )
            alert = alert_service.evaluate_and_trigger_alerts(
                db=db,
                prediction=prediction,
                sensors=sensor_data.sensors.dict()
            )
            broadcast_packet = {
                "type": "TELEMETRY_UPDATE",
                "device_id": sensor_data.device_id,
                "timestamp": sensor_data.timestamp.isoformat() if sensor_data.timestamp else None,
                "sensors": sensor_data.sensors.dict(),
                "environment": sensor_data.environment.dict(),
                "prediction": {
                    "condition": prediction.prediction,
                    "confidence": prediction.confidence,
                    "risk_level": prediction.risk_level,
                    "model_version": prediction.model_version,
                    "probabilities": prediction.probabilities,
                    "top_features": prediction.top_features
                },
                "alert": {
                    "id": alert.id,
                    "title": alert.title,
                    "severity": alert.severity,
                    "message": alert.message
                } if alert else None,
                "data_source": sensor_data.data_source.value
            }

            if self.broadcast_callback:
                self.broadcast_callback(broadcast_packet)

            return broadcast_packet

        except Exception as e:
            logger.error(f"Error processing telemetry: {e}")
            return None
        finally:
            db.close()

    def _on_message(self, client, userdata, msg):
        """Processes incoming telemetry message asynchronously."""
        try:
            payload_str = msg.payload.decode("utf-8")
            topic = msg.topic
            data = json.loads(payload_str)
            logger.info(f"Received MQTT message on '{topic}': device={data.get('device_id')}")
            self.process_telemetry(data)
        except Exception as e:
            logger.error(f"Error reading MQTT message: {e}")

    def publish_command(self, device_id: str, command: Dict[str, Any]):
        """Publishes control command to ESP32 device."""
        topic = f"agriscent/device/{device_id}/command"
        self.client.publish(topic, json.dumps(command))
        logger.info(f"Published MQTT command to {topic}: {command}")

mqtt_service = MQTTService()
