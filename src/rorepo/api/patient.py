"""Patient API endpoints for managing FHIR Patient resources."""

from fastapi import APIRouter

from src.rorepo.models.patient_model import CustomPatient
from src.rorepo.storage import patient_store
from src.rorepo.service import patient_service


router = APIRouter()


@router.post("")
async def create_patient_route(resource: CustomPatient):
    """Create a new patient."""
    return await patient_service.create_patient(resource)


@router.put("/{id_}")
async def update_patient_route(id_: str, resource: CustomPatient):
    """Update an existing patient resource."""
    patient = await patient_store.update_patient(id_, resource)
    return patient.model_dump()


@router.delete("/{id_}")
async def delete_patient_route(id_: str):
    """Delete a patient resource by ID."""
    return await patient_store.delete_patient(id_)


@router.get("/{id_}")
async def get_patient(id_: str):
    """Retrieve a patient resource by ID."""
    patient_dict = await patient_store.read_patient(id_)
    # If it's an OperationOutcome, return as-is
    if patient_dict.get("resourceType") == "OperationOutcome":
        return patient_dict
    # Otherwise, cast to CustomPatient
    patient = CustomPatient(**patient_dict)
    return patient
