import numpy as np
import pandas as pd
from typing import Dict, Any, List

class FeatureExtractor:
    """Extracts statistical, dynamic, cross-sensor, and environmental composite features."""

    def __init__(self):
        self.sensor_keys = ['mq3', 'mq135', 'mq136', 'mq7', 'mq138']

    def extract_from_dict(
        self, 
        sensors: Dict[str, float], 
        environment: Dict[str, float],
        history_window: List[Dict[str, float]] = None
    ) -> Dict[str, float]:
        """Extracts feature vector from a single real-time sensor reading and optional history window."""
        features = {}

        # 1. Raw VOC sensor values
        mq3 = float(sensors.get('mq3', 200.0))
        mq135 = float(sensors.get('mq135', 150.0))
        mq136 = float(sensors.get('mq136', 180.0))
        mq7 = float(sensors.get('mq7', 120.0))
        mq138 = float(sensors.get('mq138', 160.0))

        features['mq3'] = mq3
        features['mq135'] = mq135
        features['mq136'] = mq136
        features['mq7'] = mq7
        features['mq138'] = mq138

        # 2. Environmental values
        temp = float(environment.get('temperature', 25.0))
        humid = float(environment.get('humidity', 60.0))
        soil = float(environment.get('soil_moisture', 45.0))
        light = float(environment.get('light_intensity', 800.0))

        features['temperature'] = temp
        features['humidity'] = humid
        features['soil_moisture'] = soil
        features['light_intensity'] = light

        # 3. Statistical summary across VOC array
        voc_vals = np.array([mq3, mq135, mq136, mq7, mq138])
        features['voc_total'] = float(np.sum(voc_vals))
        features['voc_mean'] = float(np.mean(voc_vals))
        features['voc_std'] = float(np.std(voc_vals))
        features['voc_max'] = float(np.max(voc_vals))
        features['voc_min'] = float(np.min(voc_vals))
        features['voc_range'] = features['voc_max'] - features['voc_min']

        # 4. Cross-sensor VOC ratios (signature fingerprints)
        features['ratio_mq3_mq138'] = round(mq3 / max(1.0, mq138), 4)
        features['ratio_mq135_mq3'] = round(mq135 / max(1.0, mq3), 4)
        features['ratio_mq136_mq135'] = round(mq136 / max(1.0, mq135), 4)
        features['ratio_mq7_mq136'] = round(mq7 / max(1.0, mq136), 4)

        # 5. Composite VOC Stress Indexes
        # Disease: high MQ3 & MQ138 (alcohol/ethanol)
        features['disease_voc_index'] = round((mq3 + mq138 * 1.2) / 2.0, 2)
        # Pest: high MQ136 & MQ7 (H2S/wounding)
        features['pest_voc_index'] = round((mq136 * 1.1 + mq7) / 2.0, 2)
        # Drought: high MQ135 & high temp & low soil moisture
        features['drought_risk_index'] = round((mq135 / max(1.0, soil)) * (temp / 25.0), 4)

        # 6. Windowed dynamic features if history buffer provided
        if history_window and len(history_window) > 1:
            for s_key in self.sensor_keys:
                series = [float(h.get(s_key, 150.0)) for h in history_window]
                features[f'{s_key}_trend'] = series[-1] - series[0]
                features[f'{s_key}_slope'] = float(np.polyfit(range(len(series)), series, 1)[0])
                features[f'{s_key}_rolling_std'] = float(np.std(series))
        else:
            for s_key in self.sensor_keys:
                features[f'{s_key}_trend'] = 0.0
                features[f'{s_key}_slope'] = 0.0
                features[f'{s_key}_rolling_std'] = 0.0

        return features

    def extract_from_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extracts canonical feature matrix from raw dataset DataFrame."""
        out = pd.DataFrame()

        # Map column names if needed
        col_map = {
            'MQ3_alcohol_ppm': 'mq3',
            'MQ135_air_quality_ppm': 'mq135',
            'MQ136_h2s_ppm': 'mq136',
            'MQ7_co_ppm': 'mq7',
            'MQ138_ethanol_ppm': 'mq138',
            'temperature_celsius': 'temperature',
            'humidity_percent': 'humidity',
            'soil_moisture_percent': 'soil_moisture',
            'light_intensity_lux': 'light_intensity'
        }
        df_clean = df.rename(columns=col_map)

        for s in ['mq3', 'mq135', 'mq136', 'mq7', 'mq138', 'temperature', 'humidity', 'soil_moisture', 'light_intensity']:
            if s in df_clean.columns:
                out[s] = df_clean[s]
            else:
                out[s] = 150.0

        voc_cols = ['mq3', 'mq135', 'mq136', 'mq7', 'mq138']
        out['voc_total'] = df_clean[voc_cols].sum(axis=1)
        out['voc_mean'] = df_clean[voc_cols].mean(axis=1)
        out['voc_std'] = df_clean[voc_cols].std(axis=1)
        out['voc_max'] = df_clean[voc_cols].max(axis=1)
        out['voc_min'] = df_clean[voc_cols].min(axis=1)
        out['voc_range'] = out['voc_max'] - out['voc_min']

        out['ratio_mq3_mq138'] = out['mq3'] / out['mq138'].replace(0, 1.0)
        out['ratio_mq135_mq3'] = out['mq135'] / out['mq3'].replace(0, 1.0)
        out['ratio_mq136_mq135'] = out['mq136'] / out['mq135'].replace(0, 1.0)
        out['ratio_mq7_mq136'] = out['mq7'] / out['mq136'].replace(0, 1.0)

        out['disease_voc_index'] = (out['mq3'] + out['mq138'] * 1.2) / 2.0
        out['pest_voc_index'] = (out['mq136'] * 1.1 + out['mq7']) / 2.0
        out['drought_risk_index'] = (out['mq135'] / out['soil_moisture'].replace(0, 1.0)) * (out['temperature'] / 25.0)

        out['mq3_trend'] = 0.0
        out['mq3_slope'] = 0.0
        out['mq3_rolling_std'] = 0.0
        out['mq135_trend'] = 0.0
        out['mq135_slope'] = 0.0
        out['mq135_rolling_std'] = 0.0
        out['mq136_trend'] = 0.0
        out['mq136_slope'] = 0.0
        out['mq136_rolling_std'] = 0.0
        out['mq7_trend'] = 0.0
        out['mq7_slope'] = 0.0
        out['mq7_rolling_std'] = 0.0
        out['mq138_trend'] = 0.0
        out['mq138_slope'] = 0.0
        out['mq138_rolling_std'] = 0.0

        return out
