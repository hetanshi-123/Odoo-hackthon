from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from .. import models, schemas
from ..dependencies import get_db

router = APIRouter(prefix="/fuel-refills", tags=["Fuel Refills"])

@router.post("/", response_model=schemas.FuelRefill)
def create_fuel_refill(log: schemas.FuelRefillCreate, db: Session = Depends(get_db)):
    # Validation Rules
    if log.quantity_liters <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0")
    if log.total_cost <= 0:
        raise HTTPException(status_code=400, detail="Total cost must be greater than 0")
    if log.refill_date > date.today():
        raise HTTPException(status_code=400, detail="Refill date cannot be in the future")
        
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == log.vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    db_log = models.FuelRefill(**log.model_dump())
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

@router.get("/", response_model=List[schemas.FuelRefill])
def read_fuel_refills(db: Session = Depends(get_db)):
    return db.query(models.FuelRefill).all()

@router.get("/{vehicle_id}", response_model=List[schemas.FuelRefill])
def read_vehicle_fuel_refills(vehicle_id: int, db: Session = Depends(get_db)):
    refills = db.query(models.FuelRefill).filter(models.FuelRefill.vehicle_id == vehicle_id).all()
    return refills

@router.delete("/{id}")
def delete_fuel_refill(id: int, db: Session = Depends(get_db)):
    db_log = db.query(models.FuelRefill).filter(models.FuelRefill.id == id).first()
    if not db_log:
        raise HTTPException(status_code=404, detail="Fuel record not found")
    db.delete(db_log)
    db.commit()
    return {"message": "Fuel record deleted successfully"}
