from typing import Dict, Any

class ScenarioGenerator:
    """Predefined Symposium Demo Scenarios for real-time live presentation."""

    SCENARIOS = {
        "healthy": {
            "title": "Healthy Baseline",
            "mq3": 190.0, "mq135": 140.0, "mq136": 175.0, "mq7": 115.0, "mq138": 155.0,
            "temp": 25.5, "humid": 62.0, "soil": 48.0, "light": 820.0
        },
        "early_stress": {
            "title": "Pre-Symptomatic Early Stress Signal",
            "mq3": 230.0, "mq135": 175.0, "mq136": 195.0, "mq7": 135.0, "mq138": 190.0,
            "temp": 28.0, "humid": 55.0, "soil": 38.0, "light": 900.0
        },
        "disease": {
            "title": "Fungal/Pathogen Infection (Ethanol & Esters Spike)",
            "mq3": 310.0, "mq135": 195.0, "mq136": 210.0, "mq7": 140.0, "mq138": 285.0,
            "temp": 27.2, "humid": 74.0, "soil": 52.0, "light": 650.0
        },
        "pest": {
            "title": "Insect Attack (Wounding H2S & Esters)",
            "mq3": 220.0, "mq135": 185.0, "mq136": 275.0, "mq7": 190.0, "mq138": 180.0,
            "temp": 26.0, "humid": 60.0, "soil": 42.0, "light": 780.0
        },
        "drought": {
            "title": "Severe Water Stress",
            "mq3": 205.0, "mq135": 245.0, "mq136": 220.0, "mq7": 150.0, "mq138": 165.0,
            "temp": 34.5, "humid": 38.0, "soil": 12.0, "light": 1100.0
        },
        "recovery": {
            "title": "Post-Treatment Recovery Phase",
            "mq3": 205.0, "mq135": 150.0, "mq136": 180.0, "mq7": 120.0, "mq138": 160.0,
            "temp": 26.0, "humid": 60.0, "soil": 45.0, "light": 800.0
        }
    }

    @classmethod
    def get_scenario_params(cls, name: str) -> Dict[str, Any]:
        return cls.SCENARIOS.get(name.lower(), cls.SCENARIOS["healthy"])
