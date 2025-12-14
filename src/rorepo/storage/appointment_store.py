"""Appointment storage operations for managing appointment data in the database."""

import json

from src.rorepo.storage.tables import AppointmentTable
from src.rorepo.models.Appointment_model import CustomAppointment


# Save new appointment
async def save_appointment(id_: str, resource: CustomAppointment):
    """Save a new appointment to the database."""
    resource.id = id_
    await AppointmentTable(
        id=id_,
        data=resource.model_dump_json(),
        status=resource.status,
        start=str(resource.start) if resource.start else None,
        end=str(resource.end) if resource.end else None,
        patient_ref=resource.participant[0].actor.reference if resource.participant else None,
    ).save()
    return resource


async def update_appointment(id_: str, resource: CustomAppointment):
    """Update an existing appointment in the database."""
    existing = await AppointmentTable.select().where(AppointmentTable.id == id_).first()
    if not existing:
        raise ValueError("Appointment not found")

    await (
        AppointmentTable.update(
            {
                AppointmentTable.data: resource.model_dump_json(),
                AppointmentTable.status: resource.status,
                AppointmentTable.start: str(resource.start) if resource.start else None,
                AppointmentTable.end: str(resource.end) if resource.end else None,
                AppointmentTable.patient_ref: resource.participant[0].actor.reference if resource.participant else None,
            }
        )
        .where(AppointmentTable.id == id_)
        .run()
    )

    resource.id = id_
    return resource


async def delete_appointment(id_: str):
    """Delete an appointment from the database."""
    existing = await AppointmentTable.select().where(AppointmentTable.id == id_).first()
    if not existing:
        raise ValueError("Appointment not found")

    await AppointmentTable.delete().where(AppointmentTable.id == id_).run()
    return {"deleted": id_}


async def read_appointment(id_: str):
    """Read an appointment from the database by ID."""
    existing = await AppointmentTable.objects().get(AppointmentTable.id == id_)
    if not existing:
        return None
    return json.loads(existing.data)  # convert string → dict
