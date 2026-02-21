from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import func
from .. import models, schemas
from ..dependencies import get_db

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/kpis", response_model=schemas.DashboardKPIs)
def get_dashboard_kpis(db: Session = Depends(get_db)):
    active_fleet = db.query(models.Vehicle).filter(models.Vehicle.status == models.VehicleStatus.ON_TRIP).count()
    maintenance_alerts = db.query(models.Vehicle).filter(models.Vehicle.status == models.VehicleStatus.IN_SHOP).count()
    
    total_active_pool = db.query(models.Vehicle).filter(models.Vehicle.status != models.VehicleStatus.OUT_OF_SERVICE).count()
    utilization_rate = (active_fleet / total_active_pool * 100) if total_active_pool > 0 else 0
    
    pending_cargo = db.query(models.Trip).filter(models.Trip.status == models.TripStatus.DRAFT).count()
    
    return {
        "active_fleet": active_fleet,
        "maintenance_alerts": maintenance_alerts,
        "utilization_rate": round(utilization_rate, 1),
        "pending_cargo": pending_cargo
    }

@router.get("/fleet", response_model=schemas.FleetFilterResponse)
def get_filtered_fleet(
    vehicle_type: Optional[str] = None,
    status: Optional[str] = None,
    region: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Vehicle)
    
    if vehicle_type:
        query = query.filter(models.Vehicle.vehicle_type == vehicle_type)
    if status:
        query = query.filter(models.Vehicle.status == status)
    if region:
        query = query.filter(models.Vehicle.region == region)
        
    vehicles = query.all()
    
    fleet_with_drivers = []
    for v in vehicles:
        assigned_driver = None
        if v.status == models.VehicleStatus.ON_TRIP:
            active_trip = db.query(models.Trip).filter(
                models.Trip.vehicle_id == v.id,
                models.Trip.status == models.TripStatus.DISPATCHED
            ).first()
            if active_trip and active_trip.driver:
                assigned_driver = active_trip.driver.name
        
        v_dict = {c.name: getattr(v, c.name) for c in v.__table__.columns}
        v_dict["assigned_driver"] = assigned_driver
        fleet_with_drivers.append(v_dict)
    
    regions = [r[0] for r in db.query(models.Vehicle.region).distinct().all()]
    
    # Graph Data: Status Distribution
    status_counts = db.query(models.Vehicle.status, func.count(models.Vehicle.id)).group_by(models.Vehicle.status).all()
    status_distribution = [{"name": s[0].value if hasattr(s[0], 'value') else s[0], "value": s[1]} for s in status_counts]
    
    return {
        "vehicles": fleet_with_drivers,
        "regions": regions,
        "status_distribution": status_distribution
    }
