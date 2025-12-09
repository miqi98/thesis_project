# src/rorepo/main.py
"""Main FastAPI application for the FHIR repository."""

from fastapi import FastAPI
from src.rorepo.api import patient, service_request, appointment

app = FastAPI(title="SMRTup FHIR Simulation")

# Include routers from separate modules
app.include_router(patient.router, prefix="/Patient", tags=["Patient"])
app.include_router(service_request.router, prefix="/ServiceRequest", tags=["ServiceRequest"])
app.include_router(appointment.router, prefix="/Appointment", tags=["Appointment"])
