"""Custom appointment model with additional validation."""

from fhir.resources.appointment import Appointment as FhirAppointment
from pydantic import model_validator, ConfigDict


# Custom subclass of FHIR Appointment
class CustomAppointment(FhirAppointment):
    """Custom appointment model with CodeX RT constraints."""

    model_config = ConfigDict(extra="allow")
    """Custom appointment model with CodeX RT constraints."""

    @model_validator(mode="after")
    def check_required_fields(self):
        """Validate that the appointment has required fields.

        - a status (booked, arrived, fulfilled, cancelled),
        - at least one participant (Patient + Device/Location),
        - a start and end time.
        """
        if not self.status:
            raise ValueError("Appointment must have a status (booked, arrived, fulfilled, cancelled)")
        if not self.participant or len(self.participant) < 1:
            raise ValueError("Appointment must have at least one participant (Patient, Device/Location)")
        if not self.start or not self.end:
            raise ValueError("Appointment must have start and end times defined")
        return self

    @model_validator(mode="after")
    def check_status_values(self):
        """Ensure status is constrained to CodeX RT allowed values."""
        """Ensure status is constrained to CodeX RT allowed values."""
        allowed_status = {"booked", "arrived", "fulfilled", "cancelled"}
        if self.status not in allowed_status:
            raise ValueError(f"Appointment status must be one of {allowed_status}")
        return self

    @model_validator(mode="after")
    def check_time_consistency(self):
        """Ensure end time is later than start time."""
        if self.start and self.end and self.end <= self.start:
            raise ValueError("Appointment end time must be later than start time")
        return self
