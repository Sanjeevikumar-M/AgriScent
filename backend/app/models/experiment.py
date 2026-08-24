from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from backend.app.db.database import Base

class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(String(64), unique=True, index=True, nullable=False)
    title = Column(String(256), nullable=False)
    crop = Column(String(64), nullable=False)
    plant_id = Column(String(64), nullable=False)
    treatment = Column(String(128), nullable=False)
    data_source = Column(String(32), default="LABORATORY")
    status = Column(String(32), default="ACTIVE")
    notes = Column(Text, nullable=True)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
