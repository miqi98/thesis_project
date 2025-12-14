import uuid
from src.rorepo.models.Appointment_model import CustomAppointment
from src.rorepo.storage import appointment_store
from src.rorepo.helpers import fhir_utils
from pydantic import ValidationError
from fhir.resources.appointment import Appointment


class AppointmentService:
    """Service class for handling appointment operations."""

    @staticmethod
    async def create_appointment(resource: dict):
        """Create a new appointment with a generated UUID."""
        try:
            app = CustomAppointment.parse_obj(resource)
        except (ValidationError, ValueError) as e:
            return fhir_utils.handle_validation_error(e)

        id_ = str(uuid.uuid4())
        app.id = id_
        await appointment_store.save_appointment(id_, app)
        return app

    @staticmethod
    async def update_appointment(id_: str, resource: dict):
        """Update an existing appointment by ID."""
        try:
            app = CustomAppointment.parse_obj(resource)
        except (ValidationError, ValueError) as e:
            return fhir_utils.handle_validation_error(e)

        app.id = id_
        updated = await appointment_store.update_appointment(id_, app)
        if updated is None:
            return fhir_utils.raise_operation_outcome(
                "Appointment not found",
                code="not-found",
                severity="error",
                status_code=404
            )
        return updated

    @staticmethod
    async def read_appointment(id_: str):
        """Read an appointment by ID."""
        payload = await appointment_store.read_appointment(id_)
        if payload is None:
            return fhir_utils.raise_operation_outcome(
                "Appointment not found",
                code="not-found",
                severity="error",
                status_code=404
            )
        return Appointment.model_validate(payload)

    @staticmethod
    async def delete_appointment(id_: str):
        """Delete an appointment by ID."""
        deleted = await appointment_store.delete_appointment(id_)
        if not deleted:
            return fhir_utils.raise_operation_outcome(
                "Appointment not found",
                code="not-found",
                severity="error",
                status_code=404
            )
        return fhir_utils.raise_operation_outcome(
            f"Appointment {id_} successfully deleted",
            code="informational",
            severity="information",
            status_code=200
        )
