"""Patient API endpoints for managing FHIR Patient resources."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from fhir.resources.patient import Patient
import uuid

from src.rorepo.storage.tables import PatientTable
from src.rorepo.helpers.fhir_utils import operation_outcome
from src.rorepo.models.patient_model import CustomPatient
from src.rorepo.storage.patient_store import save_patient

router = APIRouter()

@router.post("/")
async def create_patient(resource: CustomPatient):
    """Create a new patient resource."""
    id_ = str(uuid.uuid4())
    save_patient(id_, resource)
    return resource

@router.put("/{id_}")
async def update_patient(id_: str, resource: Patient):
    """Update an existing patient resource."""
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))

    await PatientTable.update({PatientTable.data: resource.model_dump_json()}).where(PatientTable.id == id_).run()
    resource.id = id_
    return resource

@router.get("/{id_}")
async def read_patient(id_: str):
    """Retrieve a patient resource by ID."""
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))

    payload = existing.data
    if isinstance(payload, str):
        return Patient.model_validate_json(payload)
    return Patient.model_validate(payload)

@router.delete("/{id_}")
async def delete_patient(id_: str):
    """Delete a patient resource by ID."""
    row = await PatientTable.select().where(PatientTable.id == id_).first()
    if not row:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))

    await PatientTable.delete().where(PatientTable.id == id_).run()
    return {"deleted": id_}
