from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.db.database import get_db
from backend.app.models.device import Device
from backend.app.schemas.device import DeviceCreate, DeviceResponse, DeviceUpdate

router = APIRouter()

@router.get("/devices", response_model=List[DeviceResponse])
def list_devices(db: Session = Depends(get_db)):
    return db.query(Device).order_by(Device.last_seen.desc()).all()

@router.post("/devices", response_model=DeviceResponse)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)):
    existing = db.query(Device).filter(Device.device_id == payload.device_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Device with this ID already registered.")
    
    device = Device(
        device_id=payload.device_id,
        name=payload.name,
        crop=payload.crop,
        location=payload.location,
        firmware_version=payload.firmware_version
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    return device
