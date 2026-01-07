"""Patient storage operations for managing patient data in the database."""

import json

from src.rorepo.storage.tables import PatientTable
from src.rorepo.models.patient_model import CustomPatient
from src.rorepo.helpers import fhir_utils


# Save new patient
async def save_patient(id_: str, resource: CustomPatient):
    """Save a new patient to the database."""
    resource.id = id_
    await PatientTable(
        id=id_,
        data=resource.model_dump_json(),
        family_name=resource.name[0].family if resource.name else None,
        given_name=" ".join(resource.name[0].given) if resource.name and resource.name[0].given else None,
        birth_date=str(resource.birthDate) if resource.birthDate else None,
    ).save()
    return resource


async def update_patient(id_: str, resource: CustomPatient):
    """Update an existing patient in the database."""
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        raise fhir_utils.ValidationException([fhir_utils.Issue("Patient not found", code="not-found")], status_code=404)

    await (
        PatientTable.update(
            {
                PatientTable.data: resource.model_dump_json(),
                PatientTable.family_name: resource.name[0].family if resource.name else None,
                PatientTable.given_name: " ".join(resource.name[0].given)
                if resource.name and resource.name[0].given
                else None,
                PatientTable.birth_date: str(resource.birthDate) if resource.birthDate else None,
            }
        )
        .where(PatientTable.id == id_)
        .run()
    )

    resource.id = id_
    return resource


async def delete_patient(id_: str):
    """Delete a patient from the database."""
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        raise fhir_utils.ValidationException([fhir_utils.Issue("Patient not found", code="not-found")], status_code=404)

    await PatientTable.delete().where(PatientTable.id == id_).run()
    return {"deleted": id_}


async def read_patient(id_: str):
    """Read a patient from the database by ID."""
    existing = await PatientTable.objects().get(PatientTable.id == id_)
    if not existing:
        raise fhir_utils.ValidationException(
            [fhir_utils.Issue(message="Patient not found", code="not-found")], status_code=404
        )

    return json.loads(existing.data)  # convert string → dict
