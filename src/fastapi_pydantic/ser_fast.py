"""FastAPI module for simulating FHIR-like Patient and ServiceRequest endpoints.

Uses Pydantic models and Piccolo ORM to provide FHIR-like resources.
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import uuid

# Import Piccolo ORM tables
from fastapi_project.tables import PatientTable, ServiceRequestTable

app = FastAPI()


# ---------------------------------------------------------------------------
# Utility: OperationOutcome builder
# ---------------------------------------------------------------------------


def operation_outcome(message: str, code: str = "invalid", severity: str = "error"):
    """Build an OperationOutcome resource for error responses."""
    return {
        "resourceType": "OperationOutcome",
        "issue": [{"severity": severity, "code": code, "details": {"text": message}}],
    }


@app.get("/metadata")
def capability_statement():
    """Return the FHIR CapabilityStatement for this server."""
    # capability statement
    return {
        "resourceType": "CapabilityStatement",
        "status": "active",
        "date": "2025-11-16",
        "publisher": "SMRT FHIR Simulation Server",
        "kind": "instance",
        "software": {"name": "FastAPI FHIR Simulation", "version": "1.0.0"},
        "fhirVersion": "4.0.1",
        "format": ["json"],
        "rest": [
            {
                "mode": "server",
                "resource": [
                    {
                        "type": "Patient",
                        "interaction": [{"code": "read"}, {"code": "create"}, {"code": "update"}, {"code": "delete"}],
                    },
                    {
                        "type": "ServiceRequest",
                        "interaction": [{"code": "read"}, {"code": "create"}, {"code": "update"}, {"code": "delete"}],
                    },
                ],
            }
        ],
    }


# ---------------------------------------------------------------------------
# Health check endpoints
# ---------------------------------------------------------------------------


@app.get("/")
def read_root():
    """Root endpoint returning a welcome message."""
    return {"message": "Hello"}


@app.get("/ping")
def ping():
    """Health check endpoint."""
    return {"status": "OK"}


# ---------------------------------------------------------------------------
# Patient resource
# ---------------------------------------------------------------------------


class Patient(BaseModel):
    """Pydantic model for FHIR Patient resource."""

    resourceType: str = "Patient"
    id: Optional[str] = None
    identifier: Optional[List[Dict]] = None
    name: Optional[List[Dict]] = None
    telecom: Optional[List[Dict]] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    address: Optional[List[Dict]] = None


@app.post("/Patient")
async def create_patient(patient: Patient):
    """Create a new Patient resource."""
    if not patient.name and not patient.identifier and not patient.telecom:
        return JSONResponse(
            status_code=422,
            content={
                "resourceType": "OperationOutcome",
                "issue": [
                    {
                        "severity": "error",
                        "code": "invalid",
                        "details": {"text": "Patient must have at least a name, identifier, or telecom"},
                    }
                ],
            },
        )
    id_ = str(uuid.uuid4())
    existing = await PatientTable.objects().where(PatientTable.id == id_).first()
    if existing:
        return JSONResponse(status_code=409, content=operation_outcome("Patient already exists", "duplicate"))

    patient_dict = patient.dict()
    patient_dict["id"] = id_
    await PatientTable(id=id_, data=patient_dict).save()
    return patient_dict


@app.put("/Patient/{id}")
async def update_patient(id: str, patient: Patient):
    """Update an existing Patient resource."""
    existing = await PatientTable.objects().where(PatientTable.id == id).first()
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))

    patient_dict = patient.dict()
    patient_dict["id"] = id
    existing.data = patient_dict
    await existing.save()
    return patient_dict


@app.get("/Patient/{id}")
async def get_patient(id: str):
    """Retrieve a Patient resource by ID."""
    patient = await PatientTable.objects().where(PatientTable.id == id).first()
    if not patient:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))
    return patient.data


# ---------------------------------------------------------------------------
# ServiceRequest resource
# ---------------------------------------------------------------------------


class ServiceRequest(BaseModel):
    """Pydantic model for FHIR ServiceRequest resource."""

    resourceType: str = "ServiceRequest"
    id: Optional[str] = None
    status: str
    intent: str
    code: Dict
    subject: Dict
    extension: Optional[List[Dict]] = None


@app.post("/ServiceRequest")
async def create_servicerequest(service: ServiceRequest):
    """Create a new ServiceRequest resource."""
    id_ = str(uuid.uuid4())
    existing = await ServiceRequestTable.objects().where(ServiceRequestTable.id == id_).first()
    if existing:
        return JSONResponse(status_code=409, content=operation_outcome("ServiceRequest already exists", "duplicate"))

    service_dict = service.dict()
    service_dict["id"] = id_
    await ServiceRequestTable(id=id_, data=service_dict).save()
    return service_dict


@app.put("/ServiceRequest/{id}")
async def update_servicerequest(id: str, service: ServiceRequest):
    """Update an existing ServiceRequest resource."""
    existing = await ServiceRequestTable.objects().where(ServiceRequestTable.id == id).first()
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("ServiceRequest not found", "not-found"))

    service_dict = service.dict()
    service_dict["id"] = id
    existing.data = service_dict
    await existing.save()
    return service_dict


@app.get("/ServiceRequest/{id}")
async def get_servicerequest(id: str):
    """Retrieve a ServiceRequest resource by ID."""
    sr = await ServiceRequestTable.objects().where(ServiceRequestTable.id == id).first()
    if not sr:
        return JSONResponse(status_code=404, content=operation_outcome("ServiceRequest not found", "not-found"))
    return sr.data
