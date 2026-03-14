"""Patient service layer for CRUD operations."""

import uuid
from rorepo.models.patient_model import USCorePatient
from rorepo.storage import patient_store


async def create_patient(resource: USCorePatient):
    """Create a new patient with the USCorePatient profile.

    Args: A USCorePatient resource to be saved

    Returns:The saved USCorePatient resource
    """
    id_ = str(uuid.uuid4())
    return await patient_store.save_patient(id_, resource)


async def update_patient(id_: str, resource: USCorePatient):
    """Update an existing Patient.

    Args:The patient ID
        resource: The updated USCorePatient resource

    Returns:The updated USCorePatient resource
    """
    patient = await patient_store.update_patient(id_, resource)
    return patient


async def delete_patient(id_: str):
    """Delete a Patient by ID.

    Args: The patient ID to delete

    Returns:True if deletion was successful
    """
    return await patient_store.delete_patient(id_)


async def read_patient(id_: str):
    """Read a Patient by ID.

    Args:
        id_: The patient ID to read

    Returns:The USCorePatient resource

    """
    patient = await patient_store.read_patient(id_)
    return patient
