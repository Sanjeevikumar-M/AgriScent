import pytest
from backend.app.ml.preprocessing import SensorPreprocessor
from backend.app.ml.feature_extraction import FeatureExtractor
from backend.app.ml.inference import inference_engine_singleton

def test_sensor_preprocessor():
    prep = SensorPreprocessor()
    comp = prep.environmental_compensation({'mq3': 200.0}, temperature=35.0, humidity=70.0)
    assert 'mq3' in comp
    assert comp['mq3'] < 200.0 # Compensated for high temp & humidity

def test_feature_extractor_dict():
    extractor = FeatureExtractor()
    sensors = {'mq3': 200, 'mq135': 150, 'mq136': 180, 'mq7': 120, 'mq138': 160}
    env = {'temperature': 25, 'humidity': 60, 'soil_moisture': 45, 'light_intensity': 800}

    features = extractor.extract_from_dict(sensors, env)
    assert 'voc_total' in features
    assert 'ratio_mq3_mq138' in features
    assert 'disease_voc_index' in features
    assert features['voc_total'] == sum(sensors.values())

def test_inference_engine():
    sensors = {'mq3': 290, 'mq135': 190, 'mq136': 200, 'mq7': 130, 'mq138': 260}
    env = {'temperature': 27, 'humidity': 75, 'soil_moisture': 50, 'light_intensity': 700}

    result = inference_engine_singleton.predict(sensors, env)
    assert 'prediction' in result
    assert 'confidence' in result
    assert 'risk_level' in result
    assert 'top_features' in result
    assert result['confidence'] >= 0.0 and result['confidence'] <= 1.0
