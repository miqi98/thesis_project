"""RadiotherapyTreatmentSession API endpoints for managing FHIR RadiotherapyTreatmentSession resources."""

from fastapi import APIRouter

from rorepo.models.RadiotherapyTreatmentSession_model import RadiotherapyTreatmentSession
from rorepo.service import radiotherapy_treatment_session_service


router = APIRouter()


@router.post("")
async def create_radiotherapy_treatment_session_route(resource: RadiotherapyTreatmentSession):
    """Create a new radiotherapy treatment session."""
    result = await radiotherapy_treatment_session_service.create_radiotherapy_treatment_session(resource)
    return result.model_dump()


@router.put("/{id_}")
async def update_radiotherapy_treatment_session_route(id_: str, resource: RadiotherapyTreatmentSession):
    """Update an existing radiotherapy treatment session resource."""
    result = await radiotherapy_treatment_session_service.update_radiotherapy_treatment_session(id_, resource)
    return result.model_dump()


@router.delete("/{id_}")
async def delete_radiotherapy_treatment_session_route(id_: str):
    """Delete a radiotherapy treatment session resource by ID."""
    return await radiotherapy_treatment_session_service.delete_radiotherapy_treatment_session(id_)


@router.get("/{id_}")
async def get_radiotherapy_treatment_session(id_: str):
    """Retrieve a radiotherapy treatment session resource by ID."""
    patient_dict = await radiotherapy_treatment_session_service.read_radiotherapy_treatment_session(id_)
    # If it's an OperationOutcome, return as-is
    if patient_dict.get("resourceType") == "OperationOutcome":
        return patient_dict
    # Otherwise, cast to RadiotherapyTreatmentSession
    patient = RadiotherapyTreatmentSession(**patient_dict)
    return patient.model_dump()
