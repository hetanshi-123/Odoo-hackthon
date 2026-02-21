from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
import traceback
from .database import engine, Base, SessionLocal
from . import models
from .routers import vehicles, drivers, trips, maintenance, fuel, analytics, auth, dashboard

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialization Logic (Create demo users)
db = SessionLocal()
if not db.query(models.User).filter(models.User.email == "admin@fleetflow.com").first():
    admin = models.User(
        username="admin",
        email="admin@fleetflow.com",
        password_hash="admin123",
        role=models.UserRole.ADMIN
    )
    db.add(admin)

if not db.query(models.User).filter(models.User.email == "dispatcher@fleetflow.com").first():
    dispatcher = models.User(
        username="dispatcher",
        email="dispatcher@fleetflow.com",
        password_hash="dispatch123",
        role=models.UserRole.DISPATCHER
    )
    db.add(dispatcher)
db.commit()
db.close()

app = FastAPI(
    title="FleetFlow Mastery API",
    description="Advanced Fleet & Logistics Management System Backend",
    version="2.0.0"
)

# Enable CORS for Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handler for detailed 500 errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception caught: {exc}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "detail": str(exc)},
    )

# Include Routers
app.include_router(auth.router)
app.include_router(vehicles.router)
app.include_router(drivers.router)
app.include_router(trips.router)
app.include_router(maintenance.router)
app.include_router(fuel.router)
app.include_router(dashboard.router)
app.include_router(analytics.router)

@app.get("/")
def root():
    return {"message": "FleetFlow 2.0 API is Online", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
