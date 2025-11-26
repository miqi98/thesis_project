from fhir.resources.patient import Patient as FhirPatient
from pydantic import model_validator
from fastapi.responses import JSONResponse
import uuid

# Custom subclass of FHIR Patient
class CustomPatient(FhirPatient):
    @model_validator(mode="after")
    def check_required_fields(self):
        if not self.name and not self.identifier and not self.telecom:
            raise ValueError("Patient must have at least a name, identifier, or telecom")
        return self
