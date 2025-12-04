"""Patient API endpoints for managing FHIR Patient resources."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse
import uuid

from src.rorepo.helpers.fhir_utils import operation_outcome
from src.rorepo.models.patient_model import CustomPatient
from src.rorepo.storage import patient_store 

router = APIRouter()

@router.post("/")
async def create_patient(resource: CustomPatient):
    """Create a new patient resource."""
    id_ = str(uuid.uuid4())
    return await patient_store.save_patient(id_, resource)

@router.put("/{id_}")
async def update_patient_route(id_: str, resource: CustomPatient):
    """Update an existing patient resource."""
    return await patient_store.update_patient(id_, resource)

@router.delete("/{id_}")
async def delete_patient_route(id_: str):
    """Delete a patient resource by ID."""
    return await patient_store.delete_patient(id_)

@router.get("/{id_}")
async def get_patient(id_: str):
    """Retrieve a patient resource by ID."""
    patient = await patient_store.read_patient(id_)
    if not patient:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))
    return patient
