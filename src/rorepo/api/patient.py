"""Patient API endpoints for managing FHIR Patient resources."""

from fastapi import APIRouter

from rorepo.models.patient_model import USCorePatient
from rorepo.storage import patient_store
from rorepo.service import patient_service


router = APIRouter()


@router.post("")
async def create_patient_route(resource: USCorePatient):
    """Create a new patient with USCorePatient profile."""
    return await patient_service.create_patient(resource)


@router.put("/{id_}")
async def update_patient_route(id_: str, resource: USCorePatient):
    """Update an existing patient resource.

    Args:The patient ID
        resource: The updated USCorePatient resource

    Returns:The updated patient as a dictionary
    """
    patient = await patient_store.update_patient(id_, resource)
    return patient.model_dump()


@router.delete("/{id_}")
async def delete_patient_route(id_: str):
    """Delete a patient resource by ID.

    Args:The patient ID to delete

    Returns:A dict indicating the deletion was successful
    """
    return await patient_store.delete_patient(id_)


@router.get("/{id_}")
async def get_patient(id_: str):
    """Retrieve a patient resource by ID.

    Args:The patient ID to retrieve

    Returns:A USCorePatient resource
    """
    patient_dict = await patient_store.read_patient(id_)
    # If it's an OperationOutcome, return as-is
    if patient_dict.get("resourceType") == "OperationOutcome":
        return patient_dict
    # Otherwise, cast to USCorePatient
    patient = USCorePatient(**patient_dict)
    return patient
