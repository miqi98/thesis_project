"""Patient API endpoints for managing FHIR Patient resources."""

from fastapi import APIRouter

from src.rorepo.models.patient_model import CustomPatient
from src.rorepo.storage import patient_store 
from src.rorepo.service import patient_service

router = APIRouter()

@router.post("")
async def create_patient(resource: CustomPatient):
    """Create a new patient resource."""
    return await patient_service.create_patient(resource)

@router.put("{id_}")
async def update_patient_route(id_: str, resource: CustomPatient):
    """Update an existing patient resource."""
    return await patient_store.update_patient(id_, resource)

@router.delete("{id_}")
async def delete_patient_route(id_: str):
    """Delete a patient resource by ID."""
    return await patient_store.delete_patient(id_)

@router.get("{id_}")
async def get_patient(id_: str):
    """Retrieve a patient resource by ID."""
    return await patient_service.read_patient(id_)
