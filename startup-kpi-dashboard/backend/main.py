import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import auth, metrics, analytics, scenarios, insights, export, settings, admin, cohorts

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Startup KPI Dashboard API",
    description="AI-Powered Startup KPI Dashboard — Track MRR, ARR, churn, CAC, LTV, burn rate, and runway",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3003", "http://127.0.0.1:3003"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"], 
)

# Include routers
app.include_router(auth.router)
app.include_router(metrics.router)
app.include_router(analytics.router)
app.include_router(scenarios.router)
app.include_router(insights.router)
app.include_router(export.router)
app.include_router(settings.router)
app.include_router(admin.router)
app.include_router(cohorts.router)


@app.get("/")
def root():
    return {
        "message": "Startup KPI Dashboard API",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
