"""Module for storing and managing appointment data in the database."""

import json
from rorepo.storage.tables import AppointmentTable
from rorepo.models.appointment_model import SMRTAppointment
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


async def save_appointment(id_: str, resource: SMRTAppointment):
    """Persist a new appointment in the database."""
    resource.id = id_

    patient_ref = None
    device_ref = None
    if resource.participant:
        for p in resource.participant:
            if p.actor and getattr(p.actor, "reference", "").startswith("Patient/"):
                patient_ref = p.actor.reference
            elif p.actor and getattr(p.actor, "reference", "").startswith("Device/"):
                device_ref = p.actor.reference

    await AppointmentTable(
        id=id_,
        data=resource.model_dump_json(),
        status=resource.status,
        start=str(resource.start) if resource.start else None,
        end=str(resource.end) if resource.end else None,
        patient_ref=patient_ref,
        device_ref=device_ref,
    ).save()
    return resource, 201


async def check_appointment(id_: str):
    """Return the appointment row if it exists, else None."""
    existing = await AppointmentTable.select().where(AppointmentTable.id == id_).first()
    if not existing:
        return None
    return existing


async def update_appointment(id_: str, resource: SMRTAppointment):
    """Update an existing appointment in the database."""
    patient_ref = None
    device_ref = None
    if resource.participant:
        for p in resource.participant:
            if p.actor and getattr(p.actor, "reference", "").startswith("Patient/"):
                patient_ref = p.actor.reference
            elif p.actor and getattr(p.actor, "reference", "").startswith("Device/"):
                device_ref = p.actor.reference

    await (
        AppointmentTable.update(
            {
                AppointmentTable.data: resource.model_dump_json(),
                AppointmentTable.status: resource.status,
                AppointmentTable.start: str(resource.start) if resource.start else None,
                AppointmentTable.end: str(resource.end) if resource.end else None,
                AppointmentTable.patient_ref: patient_ref,
                AppointmentTable.device_ref: device_ref,
            }
        )
        .where(AppointmentTable.id == id_)
        .run()
    )
    resource.id = id_
    return resource


async def delete_appointment(id_: str):
    """Delete an appointment from the database."""
    existing = await check_appointment(id_)
    if not existing:
        raise_validation_error([Issue(message="Appointment not found", code="not-found")], id_)

    await AppointmentTable.delete().where(AppointmentTable.id == id_).run()
    return None, 204


async def read_appointment(id_: str):
    """To read the appointment simply."""
    existing = await AppointmentTable.select().where(AppointmentTable.id == id_).first()
    if not existing:
        raise_validation_error([Issue(message="Appointment not found", code="not-found")], id_)

    # If existing is a dict
    if isinstance(existing, dict):
        return json.loads(existing["data"])

    # If existing is a row object
    return json.loads(existing.data)


async def search_appointments_by_patient(patient_id: str):
    """Retrieve all appointments for a specific patient."""
    # Ensure we are querying the exact reference string stored in the database
    patient_ref = f"Patient/{patient_id}" if not patient_id.startswith("Patient/") else patient_id

    records = await AppointmentTable.select().where(AppointmentTable.patient_ref == patient_ref)

    # Return the parsed JSON data for each record found
    return [json.loads(record["data"]) if isinstance(record, dict) else json.loads(record.data) for record in records]
