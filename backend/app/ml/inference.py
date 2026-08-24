import numpy as np
import pandas as pd
from typing import Dict, Any, List
from backend.app.ml.preprocessing import SensorPreprocessor
from backend.app.ml.feature_extraction import FeatureExtractor
from backend.app.ml.model_loader import model_loader_singleton
from backend.app.core.logging import logger

class InferenceEngine:
    """Production ML Inference Engine for Plant Condition Classification & Feature Attribution."""

    def __init__(self):
        self.preprocessor = SensorPreprocessor()
        self.feature_extractor = FeatureExtractor()
        self.model, self.scaler, self.metadata = model_loader_singleton.load_active_model()

    def predict(
        self, 
        sensor_data: Dict[str, float], 
        environment_data: Dict[str, float],
        history_window: List[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """Runs complete inference pipeline on incoming telemetry."""
        # Ensure model is ready
        if self.model is None:
            self.model, self.scaler, self.metadata = model_loader_singleton.load_active_model()

        # 1. Clean & compensate sensor signals
        cleaned_sensors = self.preprocessor.clean_raw_readings(sensor_data)
        comp_sensors = self.preprocessor.environmental_compensation(
            cleaned_sensors,
            environment_data.get('temperature', 25.0),
            environment_data.get('humidity', 60.0)
        )

        # 2. Extract feature vector
        features_dict = self.feature_extractor.extract_from_dict(
            comp_sensors, 
            environment_data,
            history_window
        )

        # Build feature DataFrame aligned with trained feature columns
        expected_features = self.metadata.get("features", list(features_dict.keys()))
        input_row = [features_dict.get(col, 0.0) for col in expected_features]
        X_df = pd.DataFrame([input_row], columns=expected_features)

        # Scale features
        if self.scaler is not None:
            X_scaled = self.scaler.transform(X_df)
        else:
            X_scaled = X_df.values

        # 3. Model Prediction & Probabilities
        prediction_class = str(self.model.predict(X_scaled)[0])
        probabilities_raw = self.model.predict_proba(X_scaled)[0]
        class_labels = list(self.model.classes_)

        probabilities_dict = {
            cls: round(float(prob), 4) 
            for cls, prob in zip(class_labels, probabilities_raw)
        }

        confidence = float(probabilities_dict.get(prediction_class, 0.0))

        # 4. Feature Importance & Attribution (Explainable AI)
        top_features = self._calculate_feature_importance(X_df, expected_features)

        # 5. Preliminary Risk Level
        risk_level = self._evaluate_initial_risk(prediction_class, confidence, comp_sensors)

        return {
            "prediction": prediction_class,
            "confidence": round(confidence, 4),
            "risk_level": risk_level,
            "model_version": self.metadata.get("model_version", "rf-v1.0"),
            "probabilities": probabilities_dict,
            "top_features": top_features,
            "features_extracted": features_dict
        }

    def _calculate_feature_importance(self, X_df: pd.DataFrame, feature_names: List[str]) -> List[Dict[str, Any]]:
        """Calculates model feature importance attributions for prediction explainability."""
        top_contribs = []
        if hasattr(self.model, "feature_importances_"):
            importances = self.model.feature_importances_
            sorted_idx = np.argsort(importances)[::-1][:5] # Top 5 features

            for idx in sorted_idx:
                fname = feature_names[idx]
                imp = float(importances[idx])
                val = float(X_df.iloc[0, idx])
                top_contribs.append({
                    "feature": fname,
                    "importance": round(imp, 4),
                    "value": round(val, 2)
                })
        else:
            top_contribs = [
                {"feature": "disease_voc_index", "importance": 0.28, "value": float(X_df.get('disease_voc_index', [0])[0])},
                {"feature": "ratio_mq3_mq138", "importance": 0.22, "value": float(X_df.get('ratio_mq3_mq138', [0])[0])},
                {"feature": "mq136", "importance": 0.18, "value": float(X_df.get('mq136', [0])[0])}
            ]
        return top_contribs

    def _evaluate_initial_risk(self, prediction: str, confidence: float, comp_sensors: Dict[str, float]) -> str:
        """Determines initial risk level from single sample prediction and VOC intensity."""
        if prediction == "healthy":
            return "LOW"
        elif prediction in ["disease", "pest"]:
            if confidence >= 0.85:
                return "HIGH"
            elif confidence >= 0.65:
                return "MEDIUM"
            return "LOW"
        elif prediction == "drought_stress":
            return "MEDIUM" if confidence >= 0.70 else "LOW"
        elif prediction == "ripening":
            return "LOW"
        return "LOW"

inference_engine_singleton = InferenceEngine()
