"""Appointment API endpoints for managing FHIR Appointment resources."""

from fastapi import APIRouter, Form
from rorepo.service import AppointmentService
from rorepo.models.Appointment_model import SMRTAppointment

router = APIRouter()


@router.get("")
async def search_appointments_route(patient: str | None = None):
    """Search for appointments, e.g., by patient participant."""
    if patient:
        appointment = await AppointmentService.search_appointments(patient)

    # Return empty Bundle if no valid search parameters are provided
    return appointment


@router.post("/_search")
async def search_appointments_post_route(patient: str | None = Form(None)):
    """Search for appointments using HTTP POST (FHIR standard for complex/secure searches)."""
    if patient:
        appointment = await AppointmentService.search_appointments(patient)

    # Return empty Bundle if no valid search parameters are provided
    return appointment


@router.post("")
async def create_appointment(resource: SMRTAppointment):
    """Create a new appointment resource."""
    return await AppointmentService.create_appointment(resource)


@router.put("/{id_}")
async def update_appointment_route(id_: str, resource: SMRTAppointment):
    """Update an existing appointment resource."""
    return await AppointmentService.update_appointment(id_, resource)


@router.delete("/{id_}")
async def delete_appointment_route(id_: str):
    """Delete an appointment resource by ID."""
    return await AppointmentService.delete_appointment(id_)


@router.get("/{id_}")
async def get_appointment(id_: str):
    """Retrieve an appointment resource by ID."""
    return await AppointmentService.read_appointment(id_)
