"""Patient service layer for CRUD operations."""

import uuid
from src.rorepo.models.patient_model import CustomPatient
from src.rorepo.storage import patient_store


async def create_patient(resource: CustomPatient):
    """Create a new Patient."""
    id_ = str(uuid.uuid4())
    return await patient_store.save_patient(id_, resource)


async def update_patient(id_: str, resource: CustomPatient):
    """Update an existing Patient."""
    return await patient_store.update_patient(id_, resource)


async def delete_patient(id_: str):
    """Delete a Patient by ID."""
    return await patient_store.delete_patient(id_)


async def read_patient(id_: str):
    """Read a Patient by ID."""
    return await patient_store.read_patient(id_)
