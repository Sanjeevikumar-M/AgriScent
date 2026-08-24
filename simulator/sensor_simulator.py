import time
import numpy as np
from datetime import datetime
from typing import Dict, Any
from simulator.scenario_generator import ScenarioGenerator

class SensorSimulator:
    """Generates continuous smooth time-series MOS array telemetry with realistic noise and drift."""

    def __init__(self, device_id: str = "AGRI-ESP32-001"):
        self.device_id = device_id
        self.sample_counter = 0
        self.drift_offset = 0.0

    def generate_reading(self, scenario_name: str = "healthy", data_source: str = "SIMULATED") -> Dict[str, Any]:
        self.sample_counter += 1
        params = ScenarioGenerator.get_scenario_params(scenario_name)

        # Subtle drift accumulation over time
        self.drift_offset += np.random.normal(0, 0.05)

        def add_noise(base: float, noise_std: float = 3.0) -> float:
            val = base + np.random.normal(0, noise_std) + self.drift_offset
            return max(0.0, round(float(val), 2))

        return {
            "device_id": self.device_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "sample_id": f"SMP-{self.sample_counter:06d}",
            "sensors": {
                "mq3": add_noise(params["mq3"], 4.0),
                "mq135": add_noise(params["mq135"], 3.0),
                "mq136": add_noise(params["mq136"], 3.5),
                "mq7": add_noise(params["mq7"], 2.5),
                "mq138": add_noise(params["mq138"], 3.5)
            },
            "environment": {
                "temperature": add_noise(params["temp"], 0.3),
                "humidity": add_noise(params["humid"], 0.5),
                "soil_moisture": add_noise(params["soil"], 0.4),
                "light_intensity": add_noise(params["light"], 15.0)
            },
            "data_source": data_source.upper(),
            "battery_voltage": round(3.7 + np.random.normal(0, 0.02), 2),
            "signal_quality": int(-60 + np.random.normal(0, 3)),
            "firmware_version": "v1.2.0"
        }
