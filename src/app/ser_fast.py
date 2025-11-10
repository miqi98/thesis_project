"""FastAPI module for simulating FHIR-like endpoints using Pydantic models."""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()


@app.get("/")
def read_root():
    """Root endpoint for health check."""
    return {"message": "Hello"}


@app.get("/ping")
def ping():
    """Ping endpoint to verify service availability."""
    return {"status": "OK"}


class Patient(BaseModel):
    """Represents a patient with basic demographic information."""

    id: str
    name: str
    birthDate: str


@app.post("/Patient")
def create_patient(patient: Patient):
    """Create a new Patient resource."""
    return patient


class ServiceRequest(BaseModel):
    """Represents a simplified FHIR ServiceRequest with optional extensions."""

    resourceType: str = "ServiceRequest"
    id: str
    status: str
    intent: str
    code: dict
    subject: dict
    extension: Optional[List[dict]] = None


@app.post("/ServiceRequest")
def create_request(request: ServiceRequest):
    """Create a generic ServiceRequest."""
    return request


@app.post("/rois/ServiceRequest")
def create_rois_request(request: ServiceRequest):
    """Create a ServiceRequest scoped to the ROIS actor."""
    return {"actor": "ROIS", "data": request}


@app.post("/tms/ServiceRequest")
def create_tms_request(request: ServiceRequest):
    """Create a ServiceRequest scoped to the TMS actor."""
    return {"actor": "TMS", "data": request}


@app.put("/rois/ServiceRequest")
def update_rois_request(request: ServiceRequest):
    """Update a ServiceRequest for the ROIS actor."""
    return {"actor": "ROIS", "data": request}
