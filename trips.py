from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from .. import models, schemas
from ..dependencies import get_db

router = APIRouter(prefix="/trips", tags=["Trips"])

@router.post("/", response_model=schemas.Trip)
def create_trip(trip: schemas.TripCreate, db: Session = Depends(get_db)):
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == trip.vehicle_id).first()
    driver = db.query(models.Driver).filter(models.Driver.id == trip.driver_id).first()

    if not vehicle or not driver:
        raise HTTPException(status_code=404, detail="Vehicle or Driver not found")

    # Validation Rules
    if trip.cargo_weight > vehicle.capacity:
        raise HTTPException(status_code=400, detail="Overloaded: Cargo exceeds vehicle capacity!")
    
    if driver.license_valid_till < date.today():
        raise HTTPException(status_code=400, detail="Driver license expired!")
    
    if vehicle.status != models.VehicleStatus.AVAILABLE:
        raise HTTPException(status_code=400, detail="Vehicle is not available for dispatch")

    # Create dispatch
    db_trip = models.Trip(**trip.model_dump(), status=models.TripStatus.DISPATCHED)
    
    # Auto Update Lifecycle
    vehicle.status = models.VehicleStatus.ON_TRIP
    driver.status = models.DriverStatus.ON_TRIP
    
    db.add(db_trip)
    db.commit()
    db.refresh(db_trip)
    return db_trip

@router.patch("/{trip_id}/complete", response_model=schemas.Trip)
def complete_trip(trip_id: int, completion: schemas.TripComplete, db: Session = Depends(get_db)):
    db_trip = db.query(models.Trip).filter(models.Trip.id == trip_id).first()
    if not db_trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    db_trip.status = models.TripStatus.COMPLETED
    db_trip.odometer_end = completion.odometer_end
    
    # Release assets
    db_trip.vehicle.status = models.VehicleStatus.AVAILABLE
    db_trip.vehicle.odometer = completion.odometer_end
    db_trip.driver.status = models.DriverStatus.AVAILABLE
    db_trip.driver.trips_completed += 1

    db.commit()
    db.refresh(db_trip)
    return db_trip

@router.get("/", response_model=List[schemas.Trip])
def read_trips(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Trip).offset(skip).limit(limit).all()
