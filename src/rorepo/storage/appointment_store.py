import json
from src.rorepo.storage.tables import AppointmentTable
from src.rorepo.models.Appointment_model import CustomAppointment

async def save_appointment(id_: str, resource: CustomAppointment):
    """Persist a new appointment in the database."""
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

async def check_appointment(id_: str):
    """Return the appointment row if it exists, else None."""
    return await AppointmentTable.select().where(AppointmentTable.id == id_).first()

async def update_appointment(id_: str, resource: CustomAppointment):
    """Update an existing appointment in the database."""
    existing = await check_appointment(id_)
    if not existing:
        return None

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
    existing = await check_appointment(id_)
    if not existing:
        return None

    await AppointmentTable.delete().where(AppointmentTable.id == id_).run()
    return True

async def read_appointment(id_: str):
    existing = await AppointmentTable.select().where(AppointmentTable.id == id_).first()
    if not existing:
        return None

    # If existing is a dict
    if isinstance(existing, dict):
        return json.loads(existing["data"])

    # If existing is a row object
    return json.loads(existing.data)

