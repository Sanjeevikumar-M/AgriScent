from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime

class ExperimentCreate(BaseModel):
    experiment_id: str = Field(..., example="EXP-2026-TOMATO-01")
    title: str = Field(..., example="Pathogen Inoculation VOC Response Analysis")
    crop: str = Field(..., example="Tomato")
    plant_id: str = Field(..., example="TOM-P12")
    treatment: str = Field(..., example="Fungal Spore Exposure")
    data_source: str = Field(default="LABORATORY", example="LABORATORY")
    notes: Optional[str] = None

class ExperimentResponse(ExperimentCreate):
    id: int
    status: str = "ACTIVE"
    start_time: datetime
    end_time: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
