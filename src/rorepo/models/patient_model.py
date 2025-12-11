"""Custom patient model with additional validation."""

from fhir.resources.patient import Patient as FhirPatient
from pydantic import model_validator

class CustomPatient(FhirPatient):
    """Custom patient model with CodeX Cancer Patient Profile validation."""

    @model_validator(mode="after")
    def check_codex_constraints(self):
        """Validate CodeX Cancer Patient Profile constraints."""
        # 1. Identifier required
        if not self.identifier:
            raise ValueError("CodeX constraint: Patient.identifier is required")

        # 2. Name.family and name.given required
        if not self.name or not self.name[0].family or not self.name[0].given:
            raise ValueError("CodeX constraint: Patient.name.family and name.given are required")

        # 3. BirthDate required
        if not self.birthDate:
            raise ValueError("CodeX constraint: Patient.birthDate is required")

        # 4. Gender required
        if not self.gender:
            raise ValueError("CodeX constraint: Patient.gender is required")

        # 5. Meta.profile must include Cancer Patient Profile
        expected_profile = "http://hl7.org/fhir/us/mcode/StructureDefinition/cancer-patient"
        if not self.meta or expected_profile not in self.meta.profile:
            raise ValueError(f"CodeX constraint: Patient.meta.profile must include '{expected_profile}'")

        return self

