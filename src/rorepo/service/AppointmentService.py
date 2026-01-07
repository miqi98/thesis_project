"""Helper functions for FHIR utilities.

Includes OperationOutcome generation and validation error handling.
"""

import uuid
from src.rorepo.models.Appointment_model import CustomAppointment
from src.rorepo.storage import appointment_store
from src.rorepo.storage.tables import PatientTable
from src.rorepo.helpers import fhir_utils


async def create_appointment(resource: CustomAppointment):
    """Create a new appointment with a generated UUID."""
    id_ = str(uuid.uuid4())
    resource.id = id_
    ref = resource.participant[0].actor.reference
    patient_id = ref.split("/")[1]
    existing = await PatientTable.objects().get(PatientTable.id == patient_id)
    if not existing:
        raise fhir_utils.ValidationException(
            [fhir_utils.Issue("Referenced Patient does not exist", code="not-found", location=["subject"])]
        )
    await appointment_store.save_appointment(id_, resource)
    return resource


async def update_appointment(id_: str, resource: CustomAppointment):
    """Update an existing appointment by ID."""
    resource.id = id_
    updated = await appointment_store.update_appointment(id_, resource)
    return updated


async def read_appointment(id_: str):
    """Read an appointment by ID."""
    payload = await appointment_store.read_appointment(id_)
    return payload


async def delete_appointment(id_: str):
    """Delete an appointment by ID."""
    deleted = await appointment_store.delete_appointment(id_)
    return deleted
