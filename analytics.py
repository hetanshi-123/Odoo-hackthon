from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List, Optional
import io
import csv
from .. import models, schemas
from ..dependencies import get_db
from datetime import datetime, timedelta

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.post("/send-report")
def send_report_to_email(data: dict, db: Session = Depends(get_db)):
    email = data.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Target email required")
        
    # Simulate data gathering
    total_cost = db.query(func.sum(models.FuelRefill.total_cost)).scalar() or 0
    total_maint = db.query(func.sum(models.MaintenanceLog.cost)).scalar() or 0
    
    # Simulation logic
    print("\n" + "📧" * 20)
    print(f"SENDING ANALYTICS TO: {email}")
    print(f"REPORT: Fleet Performance Summary")
    print(f"TOTAL OP-COST: ${total_cost + total_maint}")
    print(f"INSIGHTS: All systems operational")
    print("📧" * 20 + "\n")
    
    return {"message": f"Intelligence report dispatched to {email} successfully."}

@router.get("/fuel-efficiency", response_model=List[schemas.FuelEfficiency])
def get_fuel_efficiency(db: Session = Depends(get_db)):
    vehicles = db.query(models.Vehicle).all()
    results = []
    
    for v in vehicles:
        # Distance = Sum of (odometer_end - odometer_start) for completed trips
        total_km = db.query(func.sum(models.Trip.odometer_end - models.Trip.odometer_start))\
            .filter(models.Trip.vehicle_id == v.id, models.Trip.status == models.TripStatus.COMPLETED).scalar() or 0
            
        total_liters = db.query(func.sum(models.FuelRefill.quantity_liters))\
            .filter(models.FuelRefill.vehicle_id == v.id).scalar() or 0
            
        efficiency = (total_km / total_liters) if total_liters > 0 else 0
        
        results.append({
            "vehicle_id": v.id,
            "model": v.model,
            "total_km": float(total_km),
            "total_liters": float(total_liters),
            "efficiency": round(efficiency, 2)
        })
    return results

@router.get("/roi", response_model=List[schemas.VehicleROI])
def get_vehicle_roi(db: Session = Depends(get_db)):
    vehicles = db.query(models.Vehicle).all()
    results = []
    
    for v in vehicles:
        revenue = db.query(func.sum(models.Trip.revenue))\
            .filter(models.Trip.vehicle_id == v.id, models.Trip.status == models.TripStatus.COMPLETED).scalar() or 0
            
        maint_cost = db.query(func.sum(models.MaintenanceLog.cost))\
            .filter(models.MaintenanceLog.vehicle_id == v.id).scalar() or 0
            
        fuel_cost = db.query(func.sum(models.FuelRefill.total_cost))\
            .filter(models.FuelRefill.vehicle_id == v.id).scalar() or 0
            
        # (Revenue - (Maint + Fuel)) / Acquisition
        numerator = revenue - (maint_cost + fuel_cost)
        roi = (numerator / v.acquisition_cost * 100) if v.acquisition_cost > 0 else 0
        
        results.append({
            "vehicle_id": v.id,
            "model": v.model,
            "revenue": float(revenue),
            "maintenance_cost": float(maint_cost),
            "fuel_cost": float(fuel_cost),
            "acquisition_cost": float(v.acquisition_cost),
            "roi": round(roi, 2)
        })
    return results

@router.get("/cost-summary", response_model=schemas.OperationalCostSummary)
def get_cost_summary(db: Session = Depends(get_db)):
    total_fuel = db.query(func.sum(models.FuelRefill.total_cost)).scalar() or 0
    total_maint = db.query(func.sum(models.MaintenanceLog.cost)).scalar() or 0
    
    # Cost per vehicle
    vehicles = db.query(models.Vehicle).all()
    cost_per_vehicle = []
    for v in vehicles:
        f = db.query(func.sum(models.FuelRefill.total_cost)).filter(models.FuelRefill.vehicle_id == v.id).scalar() or 0
        m = db.query(func.sum(models.MaintenanceLog.cost)).filter(models.MaintenanceLog.vehicle_id == v.id).scalar() or 0
        cost_per_vehicle.append({"name": v.model, "value": float(f + m)})
        
    # Monthly Trends (Simple last 6 months)
    monthly_trends = []
    for i in range(5, -1, -1):
        target_date = datetime.now() - timedelta(days=i*30)
        month = target_date.month
        year = target_date.year
        
        m_fuel = db.query(func.sum(models.FuelRefill.total_cost))\
            .filter(extract('month', models.FuelRefill.refill_date) == month, 
                    extract('year', models.FuelRefill.refill_date) == year).scalar() or 0
                    
        m_maint = db.query(func.sum(models.MaintenanceLog.cost))\
            .filter(extract('month', models.MaintenanceLog.date) == month,
                    extract('year', models.MaintenanceLog.date) == year).scalar() or 0
        
        monthly_trends.append({
            "month": target_date.strftime("%b"),
            "costs": float(m_fuel + m_maint)
        })
        
    return {
        "total_fuel_expenses": float(total_fuel),
        "total_maintenance_expenses": float(total_maint),
        "total_operational_cost": float(total_fuel + total_maint),
        "cost_per_vehicle": cost_per_vehicle,
        "monthly_trends": monthly_trends
    }

@router.get("/insights", response_model=List[schemas.AnalyticsInsight])
def get_insights(db: Session = Depends(get_db)):
    insights = []
    
    # Low Efficiency Insight
    eff_data = get_fuel_efficiency(db)
    avg_eff = sum(e['efficiency'] for e in eff_data) / len(eff_data) if eff_data else 0
    for e in eff_data:
        if e['efficiency'] < avg_eff * 0.7 and e['efficiency'] > 0:
            insights.append({
                "type": "Critical",
                "message": f"Asset #{e['vehicle_id']} is 30% below fleet efficiency average.",
                "vehicle_id": e['vehicle_id']
            })
            
    # High Maintenance Insight
    vehicles = db.query(models.Vehicle).all()
    for v in vehicles:
        maint_count = db.query(models.MaintenanceLog).filter(models.MaintenanceLog.vehicle_id == v.id).count()
        if maint_count > 3:
            insights.append({
                "type": "Warning",
                "message": f"Frequent repairs detected for {v.model}. Consider overhaul.",
                "vehicle_id": v.id
            })
            
    # Low ROI Insight
    roi_data = get_vehicle_roi(db)
    for r in roi_data:
        if r['roi'] < 5 and r['revenue'] > 0:
            insights.append({
                "type": "Insight",
                "message": f"Low ROI on {r['model']}. Operational costs are eating profits.",
                "vehicle_id": r['vehicle_id']
            })
            
    return insights

@router.get("/export")
def export_reports(type: str = Query("csv"), db: Session = Depends(get_db)):
    if type != "csv":
        raise HTTPException(status_code=400, detail="Only CSV export is supported in this build.")
        
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Fleet Summary Header
    writer.writerow(["FLEET OPERATIONAL & FINANCIAL REPORT"])
    writer.writerow(["Generated At", datetime.now().isoformat()])
    writer.writerow([])
    
    # Data Section
    writer.writerow(["VEHICLE MODEL", "STATUS", "TOTAL KM", "FUEL COST", "MAINT COST", "REVENUE", "ROI %"])
    
    vehicles = db.query(models.Vehicle).all()
    for v in vehicles:
        km = db.query(func.sum(models.Trip.odometer_end - models.Trip.odometer_start))\
            .filter(models.Trip.vehicle_id == v.id, models.Trip.status == models.TripStatus.COMPLETED).scalar() or 0
        fuel = db.query(func.sum(models.FuelRefill.total_cost)).filter(models.FuelRefill.vehicle_id == v.id).scalar() or 0
        maint = db.query(func.sum(models.MaintenanceLog.cost)).filter(models.MaintenanceLog.vehicle_id == v.id).scalar() or 0
        rev = db.query(func.sum(models.Trip.revenue))\
            .filter(models.Trip.vehicle_id == v.id, models.Trip.status == models.TripStatus.COMPLETED).scalar() or 0
            
        roi = ((rev - (fuel + maint)) / v.acquisition_cost * 100) if v.acquisition_cost > 0 else 0
        
        writer.writerow([v.model, v.status.value, km, fuel, maint, rev, round(roi, 2)])
        
    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode()),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=fleet_report_{datetime.now().strftime('%Y%m%d')}.csv"}
    )
