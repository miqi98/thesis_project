"""Patient storage operations for managing patient data in the database."""

import json

from rorepo.storage.tables import PatientTable
from rorepo.models.patient_model import USCorePatient


# Save new patient
async def save_patient(id_: str, resource: USCorePatient):
    """Save a new patient to the database.

    Args:The patient ID
        resource: A USCorePatient resource to save

    Returns:The saved USCorePatient resource
    """
    resource.id = id_
    await PatientTable(
        id=id_,
        data=resource.model_dump_json(),
        family_name=resource.name[0].family if resource.name else None,
        given_name=" ".join(resource.name[0].given) if resource.name and resource.name[0].given else None,
        birth_date=str(resource.birthDate) if resource.birthDate else None,
    ).save()
    return resource


async def check_patient(id_: str):
    """Return the patient row if it exists, else None."""
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        return None
    return existing


async def update_patient(id_: str, resource: USCorePatient):
    """Update an existing patient in the database.

    Args: The patient ID
        resource: The updated USCorePatient resource

    Returns:The updated USCorePatient resource
    """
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
    """Delete a patient from the database.

    Args:The patient ID to delete

    Returns:A dict indicating the deletion was successful
    """
    await PatientTable.delete().where(PatientTable.id == id_).run()
    return {"deleted": id_}


async def read_patient(id_: str):
    """Read a patient from the database by ID.

    Args:The patient ID to read

    Returns: A dict representation of the USCorePatient resource
    """
    existing = await PatientTable.objects().get(PatientTable.id == id_)
    if not existing:
        return None

    return json.loads(existing.data)  # convert string → dict
