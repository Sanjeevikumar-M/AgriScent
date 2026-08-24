import numpy as np
import pandas as pd
from typing import Dict, Any, List

class SensorPreprocessor:
    """Preprocesses raw MOS sensor array data with baseline normalization and filtering."""

    def __init__(self, baselines: Dict[str, float] = None):
        self.baselines = baselines or {
            'mq3': 200.0,
            'mq135': 150.0,
            'mq136': 180.0,
            'mq7': 120.0,
            'mq138': 160.0
        }

    def clean_raw_readings(self, readings: Dict[str, float]) -> Dict[str, float]:
        """Handles missing values, clips physically impossible spikes."""
        cleaned = {}
        for sensor, val in readings.items():
            if val is None or np.isnan(val):
                val = self.baselines.get(sensor, 150.0)
            cleaned[sensor] = max(0.0, float(val))
        return cleaned

    def environmental_compensation(
        self, 
        voc_readings: Dict[str, float], 
        temperature: float, 
        humidity: float
    ) -> Dict[str, float]:
        """Adjusts MOS sensor resistance response for ambient temp and humidity fluctuations."""
        # Standard calibration reference: 25°C, 50% RH
        temp_factor = 1.0 + (temperature - 25.0) * 0.015
        humid_factor = 1.0 + (humidity - 50.0) * 0.008
        comp_factor = max(0.5, temp_factor * humid_factor)

        compensated = {}
        for sensor, val in voc_readings.items():
            compensated[sensor] = round(val / comp_factor, 2)
        return compensated

    def baseline_normalize(self, voc_readings: Dict[str, float]) -> Dict[str, float]:
        """Normalizes sensors relative to clean air baseline (Delta R / R0)."""
        normalized = {}
        for sensor, val in voc_readings.items():
            r0 = self.baselines.get(sensor, 100.0)
            normalized[f"{sensor}_norm"] = round((val - r0) / max(1.0, r0), 4)
        return normalized
