"""Appointment API endpoints for managing FHIR Appointment resources."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse
import uuid

from src.rorepo.helpers.fhir_utils import operation_outcome
from src.rorepo.models.Appointment_model import CustomAppointment
from src.rorepo.storage import appointment_store
from src.rorepo.service.AppointmentService import AppointmentService

router = APIRouter()

@router.post("")
async def create_appointment(resource: CustomAppointment):
    """Create a new appointment resource."""
    return await AppointmentService.create_appointment(resource)

@router.put("{id_}")
async def update_appointment_route(id_: str, resource: CustomAppointment):
    """Update an existing appointment resource."""
    return await appointment_store.update_appointment(id_, resource)

@router.delete("{id_}")
async def delete_appointment_route(id_: str):
    """Delete an appointment resource by ID."""
    return await appointment_store.delete_appointment(id_)

@router.get("{id_}")
async def get_appointment(id_: str):
    """Retrieve an appointment resource by ID."""
    return await AppointmentService.read_appointment(id_)
