"""Testing the constraints from codex using pytest for RadiotherapyTreatmentSession."""

import pytest
from rorepo.models.RadiotherapyTreatmentSession_model import RadiotherapyTreatmentSession
from rorepo.helpers.fhir_utils import ValidationException


"""
Tests for radiotherapy treatment session constraints.
"""


# -----------------------------
# CLASS
# -----------------------------
def test_invalid_class():
    """Test that class must be AMB or IMP."""
    data = {
        "resourceType": "Encounter",
        "class": [
            {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                        "code": "WRONG",  # Invalid class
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
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "127787004",
                        "display": "Radiotherapy procedure",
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
    assert any("class must be 'AMB' or 'IMP'" in i.message for i in issues)


# -----------------------------
# STATUS
# -----------------------------
def test_invalid_status():
    """Test that status must be in-progress or finished."""
    data = {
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
        "status": "planned",  # Invalid status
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
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "127787004",
                        "display": "Radiotherapy procedure",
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
    assert any("status must be 'in-progress' or 'finished'" in i.message for i in issues)


# -----------------------------
# SUBJECT
# -----------------------------
def test_invalid_subject():
    """Test that subject must reference a Patient."""
    data = {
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
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "127787004",
                        "display": "Radiotherapy procedure",
                    }
                ]
            }
        ],
        "subject": {"reference": "Practitioner/example-practitioner-001"},  # Not a Patient
        "location": [{"location": {"reference": "Location/example-location"}}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentSession(**data)

    issues = exc.value.issues
    assert any("subject must reference a Patient" in i.message for i in issues)


# -----------------------------
# TYPE
# -----------------------------
def test_missing_type_code():
    """Test that type must include SNOMED code 108290001."""
    data = {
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
                        "code": "wrong-code",  # Missing correct code
                        "display": "Wrong type",
                    }
                ]
            }
        ],
        "serviceType": [
            {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "127787004",
                        "display": "Radiotherapy procedure",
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
    assert any("type must include SNOMED code '108290001'" in i.message for i in issues)


# -----------------------------
# SERVICETYPE
# -----------------------------
def test_missing_service_type_code():
    """Test that serviceType must include SNOMED code 127787004."""
    data = {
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
    assert any("serviceType must include SNOMED '127787004'" in i.message for i in issues)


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
# BASEDON
# -----------------------------
def test_invalid_basedon_reference():
    """Test that basedOn must reference RadiotherapyPlannedPhase."""
    data = {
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
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "127787004",
                        "display": "Radiotherapy procedure",
                    }
                ]
            }
        ],
        "subject": {"reference": "Patient/example-patient-001"},
        "location": [{"location": {"reference": "Location/example-location"}}],
        "basedOn": [
            {
                "reference": "ServiceRequest/wrong-reference"  # Not RadiotherapyPlannedPhase
            }
        ],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentSession(**data)

    issues = exc.value.issues
    assert any("basedOn must reference RadiotherapyPlannedPhase" in i.message for i in issues)


# -----------------------------
# VALID ENCOUNTER
# -----------------------------
def test_valid_radiotherapy_treatment_session():
    """Test that a valid radiotherapy treatment session is accepted."""
    data = {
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

    # Should not raise any exception
    session = RadiotherapyTreatmentSession(**data)
    assert session.status == "in-progress"
    assert session.subject.reference == "Patient/example-patient-001"
