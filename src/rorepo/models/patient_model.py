"""US Core Patient profile with partial constraints validation.

This module provides a US Core Patient profile that implements only a subset
of the full US Core Patient constraints. The implemented constraints reflect
what is considered necessary for the SMRT use case.

Implemented constraints:
- Patient.identifier (required, must include an MRN with system 'http://hospital.org/mrn')
- Patient.name with family and given (required)
- Patient.birthDate (required, must be valid date format, cannot be in future)
- Patient.gender (required, must be 'male' or 'female')

Limitations:
    This is a partial implementation. Other US Core constraints (e.g., address,
    telecom, communication, generalPractitioner) are NOT validated.

"""

from fhir.resources.patient import Patient as FhirPatient
from pydantic import model_validator
from rorepo.helpers.fhir_utils import Issue, raise_validation_error
from datetime import datetime, date


class USCorePatient(FhirPatient):
    """Validator implementation for US Core Patient (Partial).

    This class inherits from FHIR Resources Patient and adds validation
    for a subset of US Core Patient constraints relevant to the SMRT use case.
    It does not enforce the complete US Core Patient profile.

    Limitations:
        Only partial US Core Patient constraints are applied for the SMRT use case.
        Other constraints (e.g., address, telecom) are not enforced.
    """

    @model_validator(mode="before")
    def check_uscore_constraints(cls, values):
        """Validate US Core Patient constraints (partial implementation).

        This includes validation of the required Identifier slice (MRN), which
        must contain a system of 'http://hospital.org/mrn' and a value.

        Args:
            values (dict): The dictionary of fields to validate.

        Returns:
            dict: The validated values.

        Raises:
            ValidationError: If any of the partial US Core constraints are violated.

        """
        issues = []
        # identifier required
        identifiers = values.get("identifier")
        if not identifiers:
            issues.append(Issue(message="Patient.identifier is required", code="required", location=["identifier"]))
        else:
            # Validate identifier slicing: At least one identifier must have system and value
            has_valid_identifier = False
            for ident in identifiers:
                # Handle both dict (before parsing) and object (after parsing)
                if isinstance(ident, dict):
                    sys_val = ident.get("system")
                    val_val = ident.get("value")
                else:
                    sys_val = getattr(ident, "system", None)
                    val_val = getattr(ident, "value", None)

                if sys_val == "http://hospital.org/mrn" and val_val:
                    has_valid_identifier = True
                    break
            if not has_valid_identifier:
                issues.append(
                    Issue(
                        message=(
                            "Patient must have at least one MRN identifier with system "
                            "'http://hospital.org/mrn' and a value."
                        ),
                        code="invalid",
                        location=["identifier"],
                    )
                )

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

            # FUTURE DATE CHECK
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
            allowed = {"male", "female", "other", "unknown"}
            if gender not in allowed:
                issues.append(
                    Issue(message=f"Patient.gender must be one of {allowed}", code="invalid", location=["gender"])
                )

        if issues:
            raise_validation_error(issues, values)

        return values


# Backward compatibility alias
CustomPatient = USCorePatient
