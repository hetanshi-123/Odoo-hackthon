from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..dependencies import get_db

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])

@router.post("/", response_model=schemas.Vehicle)
def create_vehicle(vehicle: schemas.VehicleCreate, db: Session = Depends(get_db)):
    db_vehicle = models.Vehicle(**vehicle.model_dump())
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle

@router.get("/", response_model=List[schemas.Vehicle])
def read_vehicles(skip: int = 0, limit: int = 100, available: bool = False, db: Session = Depends(get_db)):
    query = db.query(models.Vehicle)
    if available:
        query = query.filter(models.Vehicle.status == models.VehicleStatus.IDLE)
    
    vehicles = query.offset(skip).limit(limit).all()
    return vehicles

@router.put("/{vehicle_id}", response_model=schemas.Vehicle)
def update_vehicle(vehicle_id: int, vehicle_update: schemas.VehicleUpdate, db: Session = Depends(get_db)):
    db_vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == vehicle_id).first()
    if not db_vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    # If moving away from "On Trip", release driver
    if (vehicle_update.status and 
        db_vehicle.status == models.VehicleStatus.ON_TRIP and 
        vehicle_update.status != models.VehicleStatus.ON_TRIP):
        active_trip = db.query(models.Trip).filter(models.Trip.vehicle_id == vehicle_id, models.Trip.status == models.TripStatus.DISPATCHED).first()
        if active_trip:
            active_trip.status = models.TripStatus.CANCELLED
            if active_trip.driver:
                active_trip.driver.status = models.DriverStatus.AVAILABLE

    for key, value in vehicle_update.model_dump(exclude_unset=True).items():
        setattr(db_vehicle, key, value)
    
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle

@router.patch("/{vehicle_id}/status", response_model=schemas.Vehicle)
def update_vehicle_status(vehicle_id: int, status_update: schemas.VehicleUpdateStatus, db: Session = Depends(get_db)):
    db_vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == vehicle_id).first()
    if not db_vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    new_status = status_update.status
    old_status = db_vehicle.status
    
    # Node 8: Status Transition Rules
    allowed = False
    if old_status == new_status:
        allowed = True
    elif old_status == models.VehicleStatus.IDLE:
        if new_status in [models.VehicleStatus.ON_TRIP, models.VehicleStatus.IN_SHOP, models.VehicleStatus.OUT_OF_SERVICE]:
            allowed = True
    elif old_status == models.VehicleStatus.ON_TRIP:
        if new_status in [models.VehicleStatus.IDLE, models.VehicleStatus.IN_SHOP]:
            allowed = True
    elif old_status == models.VehicleStatus.IN_SHOP:
        if new_status == models.VehicleStatus.IDLE:
            allowed = True
            
    if not allowed:
        raise HTTPException(status_code=400, detail=f"Invalid status transition from {old_status} to {new_status}")

    # Sync Logic: Release driver if vehicle goes to In Shop (Breakdown)
    if old_status == models.VehicleStatus.ON_TRIP and new_status == models.VehicleStatus.IN_SHOP:
        active_trip = db.query(models.Trip).filter(models.Trip.vehicle_id == vehicle_id, models.Trip.status == models.TripStatus.DISPATCHED).first()
        if active_trip:
            active_trip.status = models.TripStatus.CANCELLED
            if active_trip.driver:
                active_trip.driver.status = models.DriverStatus.AVAILABLE

    db_vehicle.status = new_status
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle

@router.delete("/{vehicle_id}")
def delete_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    db_vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == vehicle_id).first()
    if not db_vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    db.delete(db_vehicle)
    db.commit()
    return {"message": "Vehicle deleted successfully"}
