"""Testing the constraints from codex using pytest for RadiotherapyTreatmentSession."""

import copy
import pytest
from pydantic import ValidationError
from rorepo.models.RadiotherapyTreatmentSession_model import RadiotherapyTreatmentSession


"""
Tests for radiotherapy treatment session constraints.
"""


BASE_SESSION = {
    "resourceType": "Encounter",
    "class": [
        {
            "coding": [
                {
                    "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                    "code": "AMB",
                }
            ]
        }
    ],
    "status": "in-progress",
    "type": [
        {
            "coding": [
                {
                    "system": "http://snomed.info/sct",
                    "code": "108290001",
                    "display": "Radiotherapy treatment planning",
                }
            ]
        }
    ],
    "serviceType": [
        {
            "concept": {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "127787004",
                        "display": "Radiotherapy procedure",
                    }
                ]
            }
        }
    ],
    "subject": {"reference": "Patient/example-patient-001"},
    "location": [{"location": {"reference": "Location/example-location"}}],
}


# -----------------------------
# CLASS
# -----------------------------
def test_invalid_class():
    """Test that class must be from ActEncounterCode."""
    data = copy.deepcopy(BASE_SESSION)
    data["class"][0]["coding"][0]["code"] = "WRONG"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentSession(**data)

    errors = exc.value.errors()
    assert any("standard ActEncounterCode" in e["msg"] for e in errors)


# -----------------------------
# STATUS
# -----------------------------
def test_invalid_status():
    """Test that status must be a valid FHIR Encounter.status value."""
    data = copy.deepcopy(BASE_SESSION)
    data["status"] = "not-a-valid-status"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentSession(**data)

    errors = exc.value.errors()
    assert any("Encounter.status must be one of" in e["msg"] for e in errors)


# -----------------------------
# STATUS - valid values
# -----------------------------
@pytest.mark.parametrize(
    "status",
    ["planned", "arrived", "triaged", "in-progress", "onleave", "finished", "cancelled", "entered-in-error", "unknown"],
)
def test_valid_status_values(status):
    """Test that all standard FHIR Encounter.status values are accepted."""
    data = copy.deepcopy(BASE_SESSION)
    data["status"] = status
    session = RadiotherapyTreatmentSession(**data)
    assert session.status == status


# -----------------------------
# SUBJECT
# -----------------------------
def test_invalid_subject():
    """Test that subject must reference a Patient."""
    data = copy.deepcopy(BASE_SESSION)
    data["subject"]["reference"] = "Practitioner/example-practitioner-001"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentSession(**data)

    errors = exc.value.errors()
    assert any("subject must reference a Patient" in e["msg"] for e in errors)


# -----------------------------
# TYPE
# -----------------------------
def test_missing_type_code():
    """Test that type must include SNOMED code 108290001."""
    data = copy.deepcopy(BASE_SESSION)
    data["type"][0]["coding"][0]["code"] = "wrong-code"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentSession(**data)

    errors = exc.value.errors()
    assert any("type must include SNOMED code '108290001'" in e["msg"] for e in errors)


# -----------------------------
# SERVICETYPE
# -----------------------------
def test_missing_service_type_code():
    """Test that serviceType must include SNOMED code 127787004."""
    data = copy.deepcopy(BASE_SESSION)
    data["serviceType"][0]["concept"]["coding"][0]["code"] = "wrong-code"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentSession(**data)

    errors = exc.value.errors()
    assert any("serviceType must include SNOMED '127787004'" in e["msg"] for e in errors)


# -----------------------------
# LOCATION
# -----------------------------
def test_missing_location():
    """Test for the presence of location."""
    data = copy.deepcopy(BASE_SESSION)
    del data["location"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentSession(**data)

    errors = exc.value.errors()
    assert any("location is required" in e["msg"] for e in errors)


# -----------------------------
# BASEDON
# -----------------------------
def test_invalid_basedon_reference():
    """Test that basedOn must reference RadiotherapyPlannedPhase."""
    data = copy.deepcopy(BASE_SESSION)
    data["basedOn"] = [{"reference": "ServiceRequest/wrong-reference"}]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentSession(**data)

    errors = exc.value.errors()
    assert any("basedOn must reference RadiotherapyPlannedPhase" in e["msg"] for e in errors)


# -----------------------------
# VALID ENCOUNTER
# -----------------------------
def test_valid_radiotherapy_treatment_session():
    """Test that a valid radiotherapy treatment session is accepted."""
    data = copy.deepcopy(BASE_SESSION)

    # Should not raise any exception
    session = RadiotherapyTreatmentSession(**data)
    assert session.status == "in-progress"
    assert session.subject.reference == "Patient/example-patient-001"
