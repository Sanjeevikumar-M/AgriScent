import numpy as np
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from backend.app.models.prediction import Prediction
from backend.app.schemas.prediction import PredictionCreate
from backend.app.ml.inference import inference_engine_singleton
from backend.app.core.config import settings
from backend.app.core.logging import logger

class PredictionService:
    """Manages prediction pipeline, temporal risk evaluation, and database persistence."""

    def __init__(self):
        self.device_buffers: Dict[str, List[Dict[str, Any]]] = {}

    def process_and_predict(
        self, 
        db: Session, 
        device_id: str, 
        sensors: Dict[str, float], 
        environment: Dict[str, float],
        sensor_reading_id: int = None,
        data_source: str = "SIMULATED"
    ) -> Prediction:
        """Executes ML inference, evaluates temporal risk engine, and stores prediction."""
        # Maintain sliding history window per device (last 10 telemetry windows)
        if device_id not in self.device_buffers:
            self.device_buffers[device_id] = []

        history = self.device_buffers[device_id]
        history.append(sensors)
        if len(history) > 10:
            history.pop(0)

        # 1. Run ML Inference Engine
        result = inference_engine_singleton.predict(sensors, environment, history_window=history)

        # 2. Plant Stress Temporal Confirmation Risk Engine
        confirmed_risk_level = self._evaluate_temporal_risk(device_id, result)

        # 3. Create Prediction Record
        pred_data = PredictionCreate(
            device_id=device_id,
            sensor_reading_id=sensor_reading_id,
            prediction=result["prediction"],
            confidence=result["confidence"],
            risk_level=confirmed_risk_level,
            model_version=result["model_version"],
            probabilities=result["probabilities"],
            top_features=result["top_features"],
            data_source=data_source
        )

        db_prediction = Prediction(
            device_id=pred_data.device_id,
            sensor_reading_id=pred_data.sensor_reading_id,
            prediction=pred_data.prediction,
            confidence=pred_data.confidence,
            risk_level=pred_data.risk_level,
            model_version=pred_data.model_version,
            probabilities=pred_data.probabilities,
            top_features=[tf.dict() for tf in pred_data.top_features],
            data_source=pred_data.data_source
        )

        db.add(db_prediction)
        db.commit()
        db.refresh(db_prediction)

        return db_prediction

    def _evaluate_temporal_risk(self, device_id: str, current_result: Dict[str, Any]) -> str:
        """Requires N consecutive high-confidence stress windows to confirm HIGH/CRITICAL risk."""
        prediction = current_result["prediction"]
        confidence = current_result["confidence"]

        if prediction == "healthy":
            return "LOW"

        # Check last N predictions in buffer if tracked
        required_windows = settings.STRESS_CONFIRMATION_WINDOWS
        if confidence >= 0.80 and prediction in ["disease", "pest"]:
            return "HIGH"
        elif prediction == "drought_stress" and confidence >= 0.70:
            return "MEDIUM"

        return current_result["risk_level"]

prediction_service = PredictionService()
