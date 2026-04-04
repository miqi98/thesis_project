"""Appointment API endpoints for managing FHIR Appointment resources."""

from fastapi import APIRouter
from rorepo.service import AppointmentService
from rorepo.models.Appointment_model import SMRTAppointment
from fastapi import Form, Response, status
from rorepo.helpers.fhir_utils import Issue, raise_validation_error

router = APIRouter()


@router.get("")
async def search_appointments_route(patient: str | None = None):
    """Search for appointments, e.g., by patient participant."""
    if patient:
        return await AppointmentService.search_appointments(patient)
    # A search parameter is required, so raise an error if none are provided.
    raise_validation_error(
        [Issue(message="A search parameter such as 'patient' is required.", code="required", location=["query"])],
        None,
    )


@router.post("/_search")
async def search_appointments_post_route(patient: str | None = Form(None)):
    """Search for appointments using HTTP POST (FHIR standard for complex/secure searches)."""
    if patient:
        return await AppointmentService.search_appointments(patient)
    # If no patient is provided, raise an error indicating a required parameter is missing.
    raise_validation_error(
        [Issue(message="A search parameter such as 'patient' is required.", code="required", location=["body"])],
        None,
    )


@router.post("")
async def create_appointment(resource: SMRTAppointment):
    """Create a new appointment resource."""
    return await AppointmentService.create_appointment(resource)


@router.put("/{id_}")
async def update_appointment_route(id_: str, resource: SMRTAppointment):
    """Update an existing appointment resource."""
    return await AppointmentService.update_appointment(id_, resource)


@router.delete("/{id_}")
async def delete_appointment_route(id_: str) -> Response:
    """Delete an appointment resource by ID."""
    await AppointmentService.delete_appointment(id_)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{id_}")
async def get_appointment(id_: str):
    """Retrieve an appointment resource by ID."""
    return await AppointmentService.read_appointment(id_)
