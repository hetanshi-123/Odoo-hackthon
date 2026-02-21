from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..dependencies import get_db

router = APIRouter(prefix="/maintenance", tags=["Maintenance"])

@router.post("/", response_model=schemas.MaintenanceLog)
def create_maintenance_log(log: schemas.MaintenanceLogCreate, db: Session = Depends(get_db)):
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == log.vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    # ✔ Fix Mismatch Logic:
    # If the vehicle was "On Trip", we must release the driver.
    if vehicle.status == models.VehicleStatus.ON_TRIP:
        active_trip = db.query(models.Trip).filter(
            models.Trip.vehicle_id == vehicle.id,
            models.Trip.status == models.TripStatus.DISPATCHED
        ).first()
        if active_trip:
            active_trip.status = models.TripStatus.CANCELLED
            if active_trip.driver:
                active_trip.driver.status = models.DriverStatus.AVAILABLE

    # Set vehicle.status = "In Shop"
    vehicle.status = models.VehicleStatus.IN_SHOP
    
    db_log = models.MaintenanceLog(**log.model_dump())
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

@router.patch("/{log_id}/complete", response_model=schemas.MaintenanceLog)
def complete_maintenance(log_id: int, db: Session = Depends(get_db)):
    db_log = db.query(models.MaintenanceLog).filter(models.MaintenanceLog.id == log_id).first()
    if not db_log:
        raise HTTPException(status_code=404, detail="Log not found")
    
    db_log.is_completed = True
    
    # Return vehicle to pool
    if db_log.vehicle:
        db_log.vehicle.status = models.VehicleStatus.IDLE
        
    db.commit()
    db.refresh(db_log)
    return db_log

@router.get("/", response_model=List[schemas.MaintenanceLog])
def read_maintenance_logs(db: Session = Depends(get_db)):
    return db.query(models.MaintenanceLog).all()
