# src/rorepo/api/patient.py
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from fhir.resources.patient import Patient
import uuid

from src.rorepo.storage.tables import PatientTable
from src.rorepo.helpers.fhir_utils import operation_outcome

router = APIRouter()

@router.post("/")
async def create_patient(resource: Patient):
    if not resource.name and not resource.identifier and not resource.telecom:
        return JSONResponse(
            status_code=422,
            content=operation_outcome("Patient must have at least a name, identifier, or telecom")
        )

    id_ = str(uuid.uuid4())
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if existing:
        return JSONResponse(status_code=409, content=operation_outcome("Patient already exists", "duplicate"))

    resource.id = id_
    await PatientTable(id=id_, data=resource.model_dump_json()).save()
    return resource

@router.put("/{id_}")
async def update_patient(id_: str, resource: Patient):
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))

    await PatientTable.update({PatientTable.data: resource.model_dump_json()}).where(PatientTable.id == id_).run()
    resource.id = id_
    return resource

@router.get("/{id_}")
async def read_patient(id_: str):
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))

    payload = existing.data
    if isinstance(payload, str):
        return Patient.model_validate_json(payload)
    return Patient.model_validate(payload)

@router.delete("/{id_}")
async def delete_patient(id_: str):
    row = await PatientTable.select().where(PatientTable.id == id_).first()
    if not row:
        return JSONResponse(status_code=404, content=operation_outcome("Patient not found", "not-found"))

    await PatientTable.delete().where(PatientTable.id == id_).run()
    return {"deleted": id_}
