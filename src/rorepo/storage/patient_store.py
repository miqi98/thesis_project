from fastapi.responses import JSONResponse
from src.rorepo.storage.tables import PatientTable
from src.rorepo.helpers.fhir_utils import operation_outcome
from src.rorepo.models.patient_model import CustomPatient

# Save new patient
async def save_patient(id_: str, resource: CustomPatient):
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if existing:
        raise ValueError("Patient already exists")

    resource.id = id_
    await PatientTable(
        id=id_,
        data=resource.model_dump_json(),
        family_name=resource.name[0].family if resource.name else None,
        given_name=" ".join(resource.name[0].given) if resource.name and resource.name[0].given else None,
        birth_date=str(resource.birthDate) if resource.birthDate else None,
    ).save()
    return resource


# Update existing patient
async def update_patient(id_: str, resource: CustomPatient):
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        raise ValueError("Patient not found")

    await PatientTable.update({
        PatientTable.data: resource.model_dump_json(),
        PatientTable.family_name: resource.name[0].family if resource.name else None,
        PatientTable.given_name: " ".join(resource.name[0].given) if resource.name and resource.name[0].given else None,
        PatientTable.birth_date: str(resource.birthDate) if resource.birthDate else None,
    }).where(PatientTable.id == id_).run()

    resource.id = id_
    return resource


# Delete patient
async def delete_patient(id_: str):
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        raise ValueError("Patient not found")

    await PatientTable.delete().where(PatientTable.id == id_).run()
    return {"deleted": id_}


async def read_patient(id_: str) -> CustomPatient | None:
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        return None

    payload = existing.data
    if isinstance(payload, str):
        return CustomPatient.model_validate_json(payload)
    return CustomPatient.model_validate(payload)