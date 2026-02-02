"""RadiotherapyTreatmentSession service layer for CRUD operations."""

import uuid
from rorepo.models.RadiotherapyTreatmentSession_model import RadiotherapyTreatmentSession

from rorepo.storage import radiotherapy_treatment_session_store


async def create_radiotherapy_treatment_session(resource: RadiotherapyTreatmentSession):
    """Create a new RadiotherapyTreatmentSession."""
    id_ = str(uuid.uuid4())
    return await radiotherapy_treatment_session_store.save_radiotherapy_treatment_session(id_, resource)


async def update_radiotherapy_treatment_session(id_: str, resource: RadiotherapyTreatmentSession):
    """Update an existing RadiotherapyTreatmentSession."""
    session = await radiotherapy_treatment_session_store.update_radiotherapy_treatment_session(id_, resource)
    return session


async def delete_radiotherapy_treatment_session(id_: str):
    """Delete a RadiotherapyTreatmentSession by ID."""
    return await radiotherapy_treatment_session_store.delete_radiotherapy_treatment_session(id_)


async def read_radiotherapy_treatment_session(id_: str):
    """Read a RadiotherapyTreatmentSession by ID."""
    session = await radiotherapy_treatment_session_store.read_radiotherapy_treatment_session(id_)
    return session
