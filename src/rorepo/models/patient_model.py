"""Custom patient model with additional validation."""

from fhir.resources.patient import Patient as FhirPatient
from pydantic import model_validator

# Custom subclass of FHIR Patient
class CustomPatient(FhirPatient):
    """Custom patient model with additional validation."""

    @model_validator(mode="after")
    def check_required_fields(self):
        """Validate that the patient has at least a name, identifier, or telecom."""
        if not self.name and not self.identifier and not self.telecom:
            raise ValueError("Patient must have at least a name, identifier, or telecom")
        return self
