from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.models.experiment import Experiment
from backend.app.schemas.experiment import ExperimentCreate
from datetime import datetime

class ExperimentService:
    """Manages research trial experiments."""

    def create_experiment(self, db: Session, payload: ExperimentCreate) -> Experiment:
        exp = Experiment(
            experiment_id=payload.experiment_id,
            title=payload.title,
            crop=payload.crop,
            plant_id=payload.plant_id,
            treatment=payload.treatment,
            data_source=payload.data_source,
            notes=payload.notes,
            start_time=datetime.utcnow()
        )
        db.add(exp)
        db.commit()
        db.refresh(exp)
        return exp

    def get_active_experiments(self, db: Session) -> List[Experiment]:
        return db.query(Experiment).filter(Experiment.status == "ACTIVE").all()

    def list_experiments(self, db: Session, limit: int = 50) -> List[Experiment]:
        return db.query(Experiment).order_by(Experiment.created_at.desc()).limit(limit).all()

experiment_service = ExperimentService()
