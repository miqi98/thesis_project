"""Helper functions for FHIR utilities.

Includes OperationOutcome generation and validation error handling.
"""

import uuid
from pydantic import ValidationError
from rorepo.models.appointment_model import SMRTAppointment
from rorepo.storage import appointment_store
from rorepo.storage.tables import PatientTable, AppointmentTable
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


async def _ensure_device_availability(resource: SMRTAppointment, appointment_id: str | None = None):
    """Ensure the device is not double-booked for the given time slot."""
    device_ref = None
    for p in resource.participant:
        if p.actor and getattr(p.actor, "reference", "").startswith("Device/"):
            device_ref = p.actor.reference
            break

    if device_ref and resource.start and resource.end:
        new_start = str(resource.start)
        new_end = str(resource.end)

        # Fetch existing appointments ONLY for this specific device
        existing_apps = await AppointmentTable.select().where(AppointmentTable.device_ref == device_ref)

        for app in existing_apps:
            # Skip checking against itself if we are updating
            if appointment_id and str(app["id"]) == appointment_id:
                continue
            # Skip cancelled or erroneously entered appointments
            if app.get("status") in ["cancelled", "entered-in-error"]:
                continue

            app_start = app.get("start")
            app_end = app.get("end")

            # Check for time overlap (start1 < end2 and end1 > start2)
            if app_start and app_end and (new_start < app_end and new_end > app_start):
                raise_validation_error(
                    [
                        Issue(
                            f"Device {device_ref} is already booked for this time slot.",
                            code="conflict",
                            location=["participant"],
                        )
                    ],
                    resource,
                )


async def create_appointment(resource: SMRTAppointment):
    """Create a new appointment with a generated UUID."""
    id_ = str(uuid.uuid4())
    resource.id = id_

    patient_id = None
    for p in resource.participant:
        if p.actor and getattr(p.actor, "reference", "").startswith("Patient/"):
            patient_id = p.actor.reference.split("/")[1]
            break

    try:
        if patient_id:
            existing = await PatientTable.objects().get(PatientTable.id == patient_id)
            if not existing:
                raise_validation_error(
                    [Issue("Referenced Patient does not exist", code="not-found", location=["participant"])], resource
                )

        await _ensure_device_availability(resource)
        await appointment_store.save_appointment(id_, resource)
        return resource
    except ValidationError:
        raise
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on create: {e}", code="processing", location=["Appointment"])], resource
        )


async def update_appointment(id_: str, resource: SMRTAppointment):
    """Update an existing appointment by ID."""
    resource.id = id_
    try:
        # 1. Check if the appointment actually exists first
        existing = await appointment_store.check_appointment(id_)
        if not existing:
            raise_validation_error([Issue(message="Appointment not found", code="not-found")], id_)

        # 2. Check if the device is available for the new time slot
        await _ensure_device_availability(resource, appointment_id=id_)

        # 3. Proceed to update
        updated = await appointment_store.update_appointment(id_, resource)
        return updated
    except ValidationError:
        raise
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on update: {e}", code="processing", location=[f"Appointment/{id_}"])],
            resource,
        )


async def read_appointment(id_: str):
    """Read an appointment by ID."""
    try:
        payload = await appointment_store.read_appointment(id_)
        return payload
    except ValidationError:
        raise
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on read: {e}", code="processing", location=[f"Appointment/{id_}"])], id_
        )


async def delete_appointment(id_: str):
    """Delete an appointment by ID."""
    try:
        deleted = await appointment_store.delete_appointment(id_)
        return deleted
    except ValidationError:
        raise
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on delete: {e}", code="processing", location=[f"Appointment/{id_}"])], id_
        )


async def search_appointments(patient: str):
    """Search appointments by patient reference and return a FHIR searchset Bundle."""
    try:
        # Extract ID if a full reference like 'Patient/123' was provided
        patient_id = patient.replace("Patient/", "")
        payloads = await appointment_store.search_appointments_by_patient(patient_id)

        # Wrap the results in a standard FHIR Bundle
        return {
            "resourceType": "Bundle",
            "type": "searchset",
            "total": len(payloads),
            "entry": [{"resource": payload} for payload in payloads],
        }
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on search: {e}", code="processing", location=["Appointment"])], patient
        )
