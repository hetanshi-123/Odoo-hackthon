from pydantic import BaseModel, ConfigDict, computed_field
from datetime import date
from typing import List, Optional
from .models import VehicleStatus, DriverStatus, TripStatus, UserRole

# Auth Schemas
class UserBase(BaseModel):
    username: str
    email: str
    role: UserRole

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class User(UserBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str
    email: str

# Vehicle Schemas
class VehicleBase(BaseModel):
    model: str
    license_plate: str
    capacity: int
    odometer: int = 0
    acquisition_cost: float = 30000.0
    vehicle_type: str = "Truck"
    region: str = "National"

class VehicleCreate(VehicleBase):
    pass

class VehicleUpdateStatus(BaseModel):
    status: VehicleStatus

class VehicleUpdate(BaseModel):
    model: Optional[str] = None
    license_plate: Optional[str] = None
    capacity: Optional[int] = None
    odometer: Optional[int] = None
    vehicle_type: Optional[str] = None
    region: Optional[str] = None
    status: Optional[VehicleStatus] = None

class Vehicle(VehicleBase):
    id: int
    status: VehicleStatus
    model_config = ConfigDict(from_attributes=True)

# Driver Schemas
class DriverBase(BaseModel):
    name: str
    license_valid_till: date
    license_type: str = "Commercial"
    safety_score: int = 100

class DriverCreate(DriverBase):
    pass

class Driver(DriverBase):
    id: int
    status: DriverStatus
    trips_completed: int
    model_config = ConfigDict(from_attributes=True)

# Trip Schemas
class TripBase(BaseModel):
    vehicle_id: int
    driver_id: int
    cargo_weight: int
    odometer_start: int
    revenue: float = 0.0

class TripCreate(TripBase):
    pass

class TripComplete(BaseModel):
    odometer_end: int

class Trip(TripBase):
    id: int
    status: TripStatus
    odometer_end: Optional[int] = None
    model_config = ConfigDict(from_attributes=True)

# Maintenance Schemas
class MaintenanceLogBase(BaseModel):
    vehicle_id: int
    service_type: str
    cost: float
    date: date
    is_completed: bool = False

class MaintenanceLogCreate(MaintenanceLogBase):
    pass

class MaintenanceLog(MaintenanceLogBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# Fuel Schemas
class FuelRefillBase(BaseModel):
    vehicle_id: int
    quantity_liters: float
    total_cost: float
    refill_date: date

class FuelRefillCreate(FuelRefillBase):
    pass

class FuelRefill(FuelRefillBase):
    id: int
    created_at: date
    
    @computed_field
    @property
    def price_per_liter(self) -> float:
        return round(self.total_cost / self.quantity_liters, 2) if self.quantity_liters > 0 else 0
        
    model_config = ConfigDict(from_attributes=True)

# Analytics Schema
class AnalyticsResponse(BaseModel):
    active_trips_count: int
    available_vehicles_count: int
    vehicles_in_service_count: int
    total_fuel_cost_per_vehicle: List[dict]
    utilization_rate: float
    total_operational_cost: float

# Dashboard Schemas
class DashboardKPIs(BaseModel):
    active_fleet: int
    maintenance_alerts: int
    utilization_rate: float
    pending_cargo: int

# Advanced Analytics Schemas
class FuelEfficiency(BaseModel):
    vehicle_id: int
    model: str
    total_km: float
    total_liters: float
    efficiency: float # km/L

class VehicleROI(BaseModel):
    vehicle_id: int
    model: str
    revenue: float
    maintenance_cost: float
    fuel_cost: float
    acquisition_cost: float
    roi: float

class OperationalCostSummary(BaseModel):
    total_fuel_expenses: float
    total_maintenance_expenses: float
    total_operational_cost: float
    cost_per_vehicle: List[dict]
    monthly_trends: List[dict]

class AnalyticsInsight(BaseModel):
    type: str # 'Warning', 'Insight', 'Critical'
    message: str
    vehicle_id: Optional[int] = None

class FullAnalyticsResponse(BaseModel):
    fuel_efficiency: List[FuelEfficiency]
    fleet_avg_efficiency: float
    roi_data: List[VehicleROI]
    cost_summary: OperationalCostSummary
    insights: List[AnalyticsInsight]

class VehicleWithDriver(Vehicle):
    assigned_driver: Optional[str] = None

class FleetFilterResponse(BaseModel):
    vehicles: List[VehicleWithDriver]
    regions: List[str]
    status_distribution: List[dict] # For the dashboard graph
