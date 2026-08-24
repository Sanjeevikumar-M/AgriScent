from datetime import datetime, timedelta
from typing import Optional, List, Dict
from sqlalchemy.orm import Session
from backend.app.models.alert import Alert
from backend.app.models.prediction import Prediction
from backend.app.schemas.alert import AlertCreate, AlertSeverityEnum, AlertTypeEnum, AlertStatusEnum
from backend.app.core.config import settings
from backend.app.core.logging import logger

class AlertService:
    """Manages intelligent rule evaluation, cooldown period filtering, and alert lifecycles."""

    def evaluate_and_trigger_alerts(
        self, 
        db: Session, 
        prediction: Prediction, 
        sensors: Dict[str, float]
    ) -> Optional[Alert]:
        """Evaluates prediction and telemetry against alert rules with strict cooldown limits."""
        device_id = prediction.device_id
        
        # Rule 1: High Stress Risk Alert
        if prediction.risk_level in ["HIGH", "CRITICAL"]:
            alert_type = AlertTypeEnum.HIGH_STRESS_RISK
            severity = AlertSeverityEnum.CRITICAL if prediction.risk_level == "CRITICAL" else AlertSeverityEnum.HIGH
            title = f"Potential Plant Stress Signal ({prediction.prediction.upper()})"
            message = (
                f"Sustained stress signature detected on device {device_id}. "
                f"AI Assessment: {prediction.prediction} with {prediction.confidence*100:.1f}% confidence."
            )

            if not self._is_in_cooldown(db, device_id, alert_type):
                return self.create_alert(db, device_id, alert_type, severity, title, message, prediction.id)

        # Rule 2: VOC Anomaly Spike
        total_voc = sum(sensors.values())
        if total_voc > 1200.0:
            alert_type = AlertTypeEnum.VOC_ANOMALY
            severity = AlertSeverityEnum.WARNING
            title = "Abnormal VOC Concentration Spike Detected"
            message = f"Aggregate VOC concentration reached {total_voc:.1f} ppm on device {device_id}."

            if not self._is_in_cooldown(db, device_id, alert_type):
                return self.create_alert(db, device_id, alert_type, severity, title, message, prediction.id)

        return None

    def _is_in_cooldown(self, db: Session, device_id: str, alert_type: str) -> bool:
        """Checks if a recent open alert of the same type was created within the cooldown window."""
        cooldown_limit = datetime.utcnow() - timedelta(seconds=settings.ALERT_COOLDOWN_SECONDS)
        recent_alert = db.query(Alert).filter(
            Alert.device_id == device_id,
            Alert.alert_type == alert_type,
            Alert.created_at >= cooldown_limit
        ).first()

        return recent_alert is not None

    def create_alert(
        self, 
        db: Session, 
        device_id: str, 
        alert_type: str, 
        severity: str, 
        title: str, 
        message: str, 
        prediction_id: Optional[int] = None
    ) -> Alert:
        """Persists new alert and logs warning."""
        alert = Alert(
            device_id=device_id,
            alert_type=alert_type,
            severity=severity,
            title=title,
            message=message,
            prediction_id=prediction_id,
            status=AlertStatusEnum.OPEN.value
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        logger.warning(f"ALERT CREATED [{severity}] device={device_id} type={alert_type} - {title}")
        return alert

    def acknowledge_alert(self, db: Session, alert_id: int, user_name: str = "operator") -> Optional[Alert]:
        """Marks alert as acknowledged."""
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if alert:
            alert.status = AlertStatusEnum.ACKNOWLEDGED.value
            alert.acknowledged_by = user_name
            alert.acknowledged_at = datetime.utcnow()
            db.commit()
            db.refresh(alert)
        return alert

alert_service = AlertService()
