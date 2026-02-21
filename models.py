import enum
from datetime import date
from typing import List, Optional
from sqlalchemy import String, Integer, Float, Date, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class UserRole(str, enum.Enum):
    ADMIN = "Admin"
    MANAGER = "Manager"
    DISPATCHER = "Dispatcher"

class VehicleStatus(str, enum.Enum):
    IDLE = "Idle"
    ON_TRIP = "On Trip"
    IN_SHOP = "In Shop"
    OUT_OF_SERVICE = "Out of Service"

class DriverStatus(str, enum.Enum):
    AVAILABLE = "Available"
    ON_TRIP = "On Trip"  # Spec said "On Trip" for driver too
    SUSPENDED = "Suspended"
    OFF_DUTY = "Off Duty"

class TripStatus(str, enum.Enum):
    DRAFT = "Draft"
    DISPATCHED = "Dispatched"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(128))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.DISPATCHER)

class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[int] = mapped_column(primary_key=True)
    model: Mapped[str] = mapped_column(String(100))
    license_plate: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    capacity: Mapped[int] = mapped_column(Integer)
    odometer: Mapped[int] = mapped_column(Integer, default=0)
    acquisition_cost: Mapped[float] = mapped_column(Float, default=30000.0)
    vehicle_type: Mapped[str] = mapped_column(String(50), default="Truck")
    region: Mapped[str] = mapped_column(String(50), default="National")
    status: Mapped[VehicleStatus] = mapped_column(
        Enum(VehicleStatus, values_callable=lambda x: [e.value for e in x]), 
        default=VehicleStatus.IDLE
    )

    trips: Mapped[List["Trip"]] = relationship(back_populates="vehicle")
    maintenance_logs: Mapped[List["MaintenanceLog"]] = relationship(back_populates="vehicle")
    fuel_refills: Mapped[List["FuelRefill"]] = relationship(back_populates="vehicle")

class Driver(Base):
    __tablename__ = "drivers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    license_valid_till: Mapped[date] = mapped_column(Date)
    license_type: Mapped[str] = mapped_column(String(20), default="Commercial")
    status: Mapped[DriverStatus] = mapped_column(
        Enum(DriverStatus, values_callable=lambda x: [e.value for e in x]), 
        default=DriverStatus.AVAILABLE
    )
    safety_score: Mapped[int] = mapped_column(Integer, default=100)
    trips_completed: Mapped[int] = mapped_column(Integer, default=0)

    trips: Mapped[List["Trip"]] = relationship(back_populates="driver")

class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    driver_id: Mapped[int] = mapped_column(ForeignKey("drivers.id"))
    cargo_weight: Mapped[int] = mapped_column(Integer)
    revenue: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[TripStatus] = mapped_column(
        Enum(TripStatus, values_callable=lambda x: [e.value for e in x]), 
        default=TripStatus.DISPATCHED
    )
    odometer_start: Mapped[int] = mapped_column(Integer)
    odometer_end: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="trips")
    driver: Mapped["Driver"] = relationship(back_populates="trips")

class MaintenanceLog(Base):
    __tablename__ = "maintenance_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    service_type: Mapped[str] = mapped_column(String(100))
    cost: Mapped[float] = mapped_column(Float)
    date: Mapped[date] = mapped_column(Date)
    is_completed: Mapped[bool] = mapped_column(Integer, default=0) # 0 for False, 1 for True

    vehicle: Mapped["Vehicle"] = relationship(back_populates="maintenance_logs")

class FuelRefill(Base):
    __tablename__ = "fuel_refills"

    id: Mapped[int] = mapped_column(primary_key=True)
    vehicle_id: Mapped[int] = mapped_column(ForeignKey("vehicles.id"))
    quantity_liters: Mapped[float] = mapped_column(Float)
    total_cost: Mapped[float] = mapped_column(Float)
    refill_date: Mapped[date] = mapped_column(Date)
    created_at: Mapped[date] = mapped_column(Date, default=date.today)

    vehicle: Mapped["Vehicle"] = relationship(back_populates="fuel_refills")
