"""creation of a custom patient with name, identifie, birthdate and gender required."""

from fhir.resources.patient import Patient as FhirPatient
from pydantic import model_validator
from src.rorepo.helpers.fhir_utils import Issue, ValidationException
from datetime import datetime, date


class CustomPatient(FhirPatient):
    """The class do heritate from the fhir.resources class patient with  codex contrains as plus."""

    @model_validator(mode="before")
    def check_codex_constraints(cls, values):
        """Adding codex contrains."""
        issues = []
        # identifier required
        if not values.get("identifier"):
            issues.append(Issue(message="Patient.identifier is required", code="required", location=["identifier"]))

        # name required
        name = values.get("name")

        if not name:
            issues.append(Issue(message="Patient.name is required", code="required", location=["name"]))
        else:
            # Always validate the FIRST name entry
            first = name[0]
            # Case 1: dict (before Pydantic parsing)
            if isinstance(first, dict):
                family = first.get("family")
                given = first.get("given")

            # Case 2: HumanName model (after parsing or during assignment validation)
            else:
                family = getattr(first, "family", None)
                given = getattr(first, "given", None)

            # Validate family
            if not family:
                issues.append(
                    Issue(message="Patient.family name is required", code="required", location=["name", "family"])
                )

            # Validate given
            if not given:
                issues.append(
                    Issue(message="Patient.given name is required", code="required", location=["name", "given"])
                )

        # birthDate required
        birth_date_raw = values.get("birthDate")
        # Missing birthDate
        if birth_date_raw is None:
            issues.append(Issue(message="Patient.birthDate is required", code="required", location=["birthDate"]))
        else:
            # Case 1: string (initial parsing)
            if isinstance(birth_date_raw, str):
                try:
                    birth_date = datetime.strptime(birth_date_raw, "%Y-%m-%d").date()
                except ValueError:
                    issues.append(
                        Issue(
                            message="Invalid birthDate format, expected YYYY-MM-DD",
                            code="invalid",
                            location=["birthDate"],
                        )
                    )
                    birth_date = None

            # Case 2: already a datetime.date (assignment validation)
            elif isinstance(birth_date_raw, date):
                birth_date = birth_date_raw

            else:
                issues.append(
                    Issue(message="birthDate must be a string or date", code="invalid", location=["birthDate"])
                )
                birth_date = None

            # FUTURE DATE CHECK not sure usefull
            if birth_date and birth_date > date.today():
                issues.append(
                    Issue(message="Patient.birthDate cannot be in the future", code="invalid", location=["birthDate"])
                )

        # gender required
        if not values.get("gender"):
            issues.append(Issue(message="Patient.gender is required", code="required", location=["gender"]))
        else:
            gender = values.get("gender")
            # Allowed FHIR values
            allowed = {"male", "female"}
            if gender not in allowed:
                issues.append(
                    Issue(message=f"Patient.gender must be one of {allowed}", code="invalid", location=["gender"])
                )

        if issues:
            raise ValidationException(issues)

        return values
