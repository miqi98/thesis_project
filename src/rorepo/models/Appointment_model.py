"""The normal fhir resources appontement with no major contraints."""

from fhir.resources.appointment import Appointment as FhirAppointment
from pydantic import model_validator
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


# Custom subclass of FHIR Appointment
class SMRTAppointment(FhirAppointment):
    """Custom appointment model with CodeX RT constraints."""

    @model_validator(mode="before")
    def check_smrt_constraint(cls, values):
        """Validate required fields: status, participant, start/end."""
        allowed_status = ["booked", "arrived", "fulfilled", "cancelled"]  # List of status value allowed by codex

        errors = []

        status = values.get("status")
        if not status:
            errors.append(Issue(message=" Appointment.status is required", code="required", location=["status"]))
        elif status not in allowed_status:
            errors.append(
                Issue(
                    message="Appointment.status must be one of [booked, arrived, fulfilled, cancelled] ",
                    code="invalid",
                    location=["status"],
                )
            )

        participant = values.get("participant")
        if not participant:
            # this is actually redundant but will keep it for now just for safety
            errors.append(
                Issue(message="Appointment.participent  is required", code="required", location=["participant"])
            )
        else:
            patient_present = False
            device_present = False

            for p in participant:
                # dict or Pydantic model
                if isinstance(p, dict):
                    actor = p.get("actor", {})
                    reference = actor.get("reference", "") if isinstance(actor, dict) else ""
                else:
                    actor = getattr(p, "actor", None)
                    reference = getattr(actor, "reference", "") if actor else ""

                if reference.startswith("Patient/"):
                    patient_present = True
                elif reference.startswith("Device/"):
                    device_present = True

            if not patient_present:
                errors.append(
                    Issue(
                        message="Appointment must include a Patient participant.", code="required", location=["actor"]
                    )
                )

            if not device_present:
                errors.append(
                    Issue(message="Appointment must include a device participant.", code="required", location=["actor"])
                )

        start = values.get("start")
        end = values.get("end")
        if not start:
            errors.append(
                Issue(message="Appointment must have start  times defined", code="required", location=["start"])
            )
        elif not end:
            errors.append(Issue(message="Appointment must have end times defined", code="required", location=["end"]))

        """Ensure end time is later than start time."""
        if start and end and end <= start:
            errors.append(
                Issue(
                    message="Appointment end time must be later than start time",
                    code="required",
                    location=["'start'&'end'"],
                )
            )
        if errors:
            raise_validation_error(errors, values)

        return values
