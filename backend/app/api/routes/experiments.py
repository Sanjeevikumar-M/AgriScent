from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.db.database import get_db
from backend.app.schemas.experiment import ExperimentCreate, ExperimentResponse
from backend.app.services.experiment_service import experiment_service

router = APIRouter()

@router.get("/experiments", response_model=List[ExperimentResponse])
def list_experiments(db: Session = Depends(get_db)):
    return experiment_service.list_experiments(db)

@router.post("/experiments", response_model=ExperimentResponse)
def create_experiment(payload: ExperimentCreate, db: Session = Depends(get_db)):
    return experiment_service.create_experiment(db, payload)
