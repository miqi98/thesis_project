"""RadiotherapyTreatmentSession service layer for CRUD operations."""

import uuid
from rorepo.models.RadiotherapyTreatmentSession_model import RadiotherapyTreatmentSession
from rorepo.storage.tables import PatientTable
from rorepo.helpers.fhir_utils import Issue, raise_validation_error

from rorepo.storage import radiotherapy_treatment_session_store


async def _validate_patient_exists(resource: RadiotherapyTreatmentSession):
    subject_ref = getattr(resource.subject, "reference", None) if resource.subject else None
    if not subject_ref or not subject_ref.startswith("Patient/"):
        raise_validation_error(
            [Issue("Referenced Patient does not exist", code="not-found", location=["subject"])],
            resource,
        )

    # Type guard: subject_ref is guaranteed to be non-None here
    assert subject_ref is not None
    patient_id = subject_ref.split("/", 1)[1]
    existing = await PatientTable.objects().get(PatientTable.id == patient_id)
    if not existing:
        raise_validation_error(
            [Issue("Referenced Patient does not exist", code="not-found", location=["subject"])],
            resource,
        )


async def create_radiotherapy_treatment_session(resource: RadiotherapyTreatmentSession):
    """Create a new RadiotherapyTreatmentSession."""
    await _validate_patient_exists(resource)
    id_ = str(uuid.uuid4())
    return await radiotherapy_treatment_session_store.save_radiotherapy_treatment_session(id_, resource)


async def update_radiotherapy_treatment_session(id_: str, resource: RadiotherapyTreatmentSession):
    """Update an existing RadiotherapyTreatmentSession."""
    await _validate_patient_exists(resource)
    session = await radiotherapy_treatment_session_store.update_radiotherapy_treatment_session(id_, resource)
    return session


async def delete_radiotherapy_treatment_session(id_: str):
    """Delete a RadiotherapyTreatmentSession by ID."""
    return await radiotherapy_treatment_session_store.delete_radiotherapy_treatment_session(id_)


async def read_radiotherapy_treatment_session(id_: str):
    """Read a RadiotherapyTreatmentSession by ID."""
    session = await radiotherapy_treatment_session_store.read_radiotherapy_treatment_session(id_)
    return session
