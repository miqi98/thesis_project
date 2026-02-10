"""Testing the constraints from codex using pytest for RadiotherapyTreatmentSession."""

import pytest
from rorepo.models.RadiotherapyTreatmentSession_model import RadiotherapyTreatmentSession
from rorepo.helpers.fhir_utils import ValidationException


"""
Tests for radiotherapy treatment session constraints.
"""


# -----------------------------
# SERVICETYPE
# -----------------------------
def test_missing_service_type():
    """Test for the presence of serviceType."""
    data = {
        "resourceType": "Encounter",
        "status": "planned",
        # Missing serviceType
        "subject": {"reference": "Patient/example-patient-001"},
        "location": [{"location": {"reference": "Location/example-location"}}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentSession(**data)

    issues = exc.value.issues
    assert any("serviceType is required" in i.message for i in issues)


def test_invalid_service_type():
    """Test for the correct serviceType."""
    data = {
        "resourceType": "Encounter",
        "status": "planned",
        "serviceType": [
            {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "wrong-code",  # Not the radiotherapy code
                    }
                ]
            }
        ],
        "subject": {"reference": "Patient/example-patient-001"},
        "location": [{"location": {"reference": "Location/example-location"}}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentSession(**data)

    issues = exc.value.issues
    assert any("serviceType must be Radiotherapy" in i.message for i in issues)


# -----------------------------
# LOCATION
# -----------------------------
def test_missing_location():
    """Test for the presence of location."""
    data = {
        "resourceType": "Encounter",
        "status": "planned",
        "serviceType": [
            {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "1287742003",
                        "display": "Radiotherapy (procedure)",
                    }
                ]
            }
        ],
        "subject": {"reference": "Patient/example-patient-001"},
        # Missing location
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentSession(**data)

    issues = exc.value.issues
    assert any("location is required" in i.message for i in issues)


# -----------------------------
# IDENTIFIER SYSTEM
# -----------------------------
def test_invalid_identifier_system():
    """Test for the correct identifier system."""
    data = {
        "resourceType": "Encounter",
        "status": "planned",
        "serviceType": [
            {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "1287742003",
                        "display": "Radiotherapy (procedure)",
                    }
                ]
            }
        ],
        "subject": {"reference": "Patient/example-patient-001"},
        "location": [{"location": {"reference": "Location/example-location"}}],
        "identifier": [
            {
                "system": "wrong-system",  # Not urn:dicom:uid
                "value": "some-value",
            }
        ],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentSession(**data)

    issues = exc.value.issues
    assert any("identifier.system must be 'urn:dicom:uid'" in i.message for i in issues)


# -----------------------------
# RADIOTHERAPY SESSION NUMBER EXTENSION
# -----------------------------
def test_invalid_radiotherapy_session_number():
    """Test for the radiotherapySessionNumber extension."""
    data = {
        "resourceType": "Encounter",
        "status": "planned",
        "serviceType": [
            {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "1287742003",
                        "display": "Radiotherapy (procedure)",
                    }
                ]
            }
        ],
        "subject": {"reference": "Patient/example-patient-001"},
        "location": [{"location": {"reference": "Location/example-location"}}],
        "extension": [
            {
                "url": "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-session-number",
                "valuePositiveInt": 0,  # Not positive
            }
        ],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentSession(**data)

    issues = exc.value.issues
    assert any("radiotherapySessionNumber must be a positive integer" in i.message for i in issues)


def test_non_positive_radiotherapy_session_number():
    """Test for non-positive radiotherapySessionNumber."""
    data = {
        "resourceType": "Encounter",
        "status": "planned",
        "serviceType": [
            {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "1287742003",
                        "display": "Radiotherapy (procedure)",
                    }
                ]
            }
        ],
        "subject": {"reference": "Patient/example-patient-001"},
        "location": [{"location": {"reference": "Location/example-location"}}],
        "extension": [
            {
                "url": "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-session-number",
                "valuePositiveInt": -1,  # Negative
            }
        ],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentSession(**data)

    issues = exc.value.issues
    assert any("radiotherapySessionNumber must be a positive integer" in i.message for i in issues)
