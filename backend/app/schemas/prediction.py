from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum

class RiskLevelEnum(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class PlantConditionEnum(str, Enum):
    HEALTHY = "healthy"
    DISEASE = "disease"
    PEST = "pest"
    DROUGHT_STRESS = "drought_stress"
    RIPENING = "ripening"

class FeatureImportance(BaseModel):
    feature: str
    importance: float
    contribution: Optional[float] = None

class PredictionCreate(BaseModel):
    device_id: str
    sensor_reading_id: Optional[int] = None
    prediction: PlantConditionEnum
    confidence: float = Field(..., ge=0.0, le=1.0)
    risk_level: RiskLevelEnum
    model_version: str
    probabilities: Dict[str, float]
    top_features: List[FeatureImportance]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    data_source: str = "SIMULATED"

class PredictionResponse(PredictionCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
