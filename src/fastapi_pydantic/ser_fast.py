"""FastAPI module for simulating FHIR-like Patient and ServiceRequest endpoints.

Uses Pydantic models and Piccolo ORM to provide FHIR-like resources.
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List, Dict
import json

# Import Piccolo ORM tables
from fastapi_project.tables import PatientTable, ServiceRequestTable

app = FastAPI()


# ---------------------------------------------------------------------------
# Health check endpoints
# ---------------------------------------------------------------------------


@app.get("/")
def read_root():
    """Return a health check message."""
    return {"message": "Hello"}


@app.get("/ping")
def ping():
    """Return service availability status."""
    return {"status": "OK"}


# ---------------------------------------------------------------------------
# Patient resource
# ---------------------------------------------------------------------------


class Patient(BaseModel):
    """FHIR Patient resource model."""

    resourceType: str = "Patient"
    id: str
    identifier: Optional[List[Dict]] = None
    name: Optional[List[Dict]] = None
    telecom: Optional[List[Dict]] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    address: Optional[List[Dict]] = None


@app.post("/Patient")
async def create_patient(patient: Patient):
    """Create a patient resource."""
    id_ = patient.id
    if not id_:
        return {"message": "The id is missing"}

    existing = await PatientTable.objects().where(PatientTable.id == id_).first()
    if existing:
        return {"message": "The id is already attributed"}

    patient_data = json.loads(patient.model_dump_json())
    await PatientTable(id=id_, data=patient_data).save()
    return {"message": f"Patient {id_} created successfully"}


@app.put("/Patient/{id}")
async def update_patient(id: str, patient: Patient):
    """Update a patient resource by ID."""
    existing = await PatientTable.objects().where(PatientTable.id == id).first()
    if not existing:
        return {"message": "Patient not found"}

    existing.data = json.loads(patient.model_dump_json())
    await existing.save()
    return {"message": f"Patient {id} updated successfully"}


@app.get("/Patient/{id}")
async def get_patient(id: str):
    """Return a patient resource by ID."""
    patient = await PatientTable.objects().where(PatientTable.id == id).first()
    if not patient:
        return {"message": "Patient not found"}
    return patient.data


# ---------------------------------------------------------------------------
# ServiceRequest resource
# ---------------------------------------------------------------------------


class ServiceRequest(BaseModel):
    """FHIR ServiceRequest resource model."""

    resourceType: str = "ServiceRequest"
    id: str
    status: str
    intent: str
    code: Dict
    subject: Dict
    extension: Optional[List[Dict]] = None


@app.post("/ServiceRequest")
async def create_servicerequest(service: ServiceRequest):
    """Create a service request resource."""
    id_ = service.id
    if not id_:
        return {"message": "The id is missing"}

    existing = await ServiceRequestTable.objects().where(ServiceRequestTable.id == id_).first()
    if existing:
        return {"message": "The id is already attributed"}

    service_data = json.loads(service.model_dump_json())
    await ServiceRequestTable(id=id_, data=service_data).save()
    return {"message": f"ServiceRequest {id_} created successfully"}


@app.put("/ServiceRequest/{id}")
async def update_servicerequest(id: str, service: ServiceRequest):
    """Update a service request resource by ID."""
    existing = await ServiceRequestTable.objects().where(ServiceRequestTable.id == id).first()
    if not existing:
        return {"message": "ServiceRequest not found"}

    existing.data = json.loads(service.model_dump_json())
    await existing.save()
    return {"message": f"ServiceRequest {id} updated successfully"}


@app.get("/ServiceRequest/{id}")
async def get_servicerequest(id: str):
    """Return a service request resource by ID."""
    sr = await ServiceRequestTable.objects().where(ServiceRequestTable.id == id).first()
    if not sr:
        return {"message": "ServiceRequest not found"}
    return sr.data
