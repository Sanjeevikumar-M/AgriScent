from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.db.database import get_db
from backend.app.models.alert import Alert
from backend.app.schemas.alert import AlertResponse, AlertUpdate
from backend.app.services.alert_service import alert_service

router = APIRouter()

@router.get("/alerts", response_model=List[AlertResponse])
def list_alerts(
    device_id: Optional[str] = None, 
    status: Optional[str] = None, 
    limit: int = Query(default=50, le=200), 
    db: Session = Depends(get_db)
):
    query = db.query(Alert)
    if device_id:
        query = query.filter(Alert.device_id == device_id)
    if status:
        query = query.filter(Alert.status == status)
    return query.order_by(Alert.created_at.desc()).limit(limit).all()

@router.post("/alerts/{alert_id}/acknowledge", response_model=AlertResponse)
def acknowledge_alert(alert_id: int, user_name: str = "operator", db: Session = Depends(get_db)):
    alert = alert_service.acknowledge_alert(db, alert_id, user_name=user_name)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")
    return alert
