"""Service layer for appointment-related business logic operations."""

import uuid
from src.rorepo.models.Appointment_model import CustomAppointment
from src.rorepo.storage import appointment_store


class AppointmentService:
    """Service class for handling appointment operations."""

    @staticmethod
    async def create_appointment(resource: CustomAppointment):
        """Create a new appointment with a generated UUID."""
        id_ = str(uuid.uuid4())  # business logic
        return await appointment_store.save_appointment(id_, resource)

    @staticmethod
    async def update_appointment(id_: str, resource: CustomAppointment):
        """Update an existing appointment by ID."""
        return await appointment_store.update_appointment(id_, resource)

    @staticmethod
    async def delete_appointment(id_: str):
        """Delete an appointment by ID."""
        return await appointment_store.delete_appointment(id_)

    @staticmethod
    async def read_appointment(id_: str):
        """Read an appointment by ID."""
        return await appointment_store.read_appointment(id_)
