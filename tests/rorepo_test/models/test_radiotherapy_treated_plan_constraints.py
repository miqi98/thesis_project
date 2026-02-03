"""Testing the constraints from codex using pytest for RadiotherapyTreatedPlan."""

import pytest
from rorepo.models.RadiotherapyTreatedPlan_model import RadiotherapyTreatedPlan
from rorepo.helpers.fhir_utils import ValidationException


"""
Tests for radiotherapy treated plan constraints.
"""


# -----------------------------
# META.PROFILE
# -----------------------------
def test_missing_codex_profile():
    """Test for the presence of META.profile."""
    data = {
        "resourceType": "Procedure",
        "status": "completed",
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "subject": {"reference": "Patient/example-patient-001"},
        "performedPeriod": {"start": "2023-01-01T00:00:00Z", "end": "2023-01-02T00:00:00Z"},
        "partOf": [{"reference": "Procedure/example-plan"}],
        # Missing meta.profile
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("meta.profile must include the Codex RT profile" in i.message for i in issues)


# -----------------------------
# STATUS
# -----------------------------
def test_missing_status():
    """Test for the presence of status."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        # Missing status
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "subject": {"reference": "Patient/example-patient-001"},
        "performedPeriod": {"start": "2023-01-01T00:00:00Z", "end": "2023-01-02T00:00:00Z"},
        "partOf": [{"reference": "Procedure/example-plan"}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("status is required" in i.message for i in issues)


# -----------------------------
# CODE
# -----------------------------
def test_missing_code():
    """Test for the presence of code."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        # Missing code
        "subject": {"reference": "Patient/example-patient-001"},
        "performedPeriod": {"start": "2023-01-01T00:00:00Z", "end": "2023-01-02T00:00:00Z"},
        "partOf": [{"reference": "Procedure/example-plan"}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("code is required" in i.message for i in issues)


def test_missing_code_coding():
    """Test for the presence of code.coding."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "code": {},  # No coding
        "subject": {"reference": "Patient/example-patient-001"},
        "performedPeriod": {"start": "2023-01-01T00:00:00Z", "end": "2023-01-02T00:00:00Z"},
        "partOf": [{"reference": "Procedure/example-plan"}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("code.coding is required" in i.message for i in issues)


# -----------------------------
# SUBJECT
# -----------------------------
def test_missing_subject():
    """Test for the presence of subject."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        # Missing subject
        "performedPeriod": {"start": "2023-01-01T00:00:00Z", "end": "2023-01-02T00:00:00Z"},
        "partOf": [{"reference": "Procedure/example-plan"}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("subject is required" in i.message for i in issues)


def test_invalid_subject_reference():
    """Test for subject referencing Patient."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "subject": {"reference": "Location/example-location"},  # Not Patient
        "performedPeriod": {"start": "2023-01-01T00:00:00Z", "end": "2023-01-02T00:00:00Z"},
        "partOf": [{"reference": "Procedure/example-plan"}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("subject must reference a Patient" in i.message for i in issues)


# -----------------------------
# PERFORMEDPERIOD
# -----------------------------
def test_missing_performed_period():
    """Test for the presence of performedPeriod."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "subject": {"reference": "Patient/example-patient-001"},
        # Missing performedPeriod
        "partOf": [{"reference": "Procedure/example-plan"}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("performedPeriod is required" in i.message for i in issues)


def test_missing_performed_period_start():
    """Test for the presence of performedPeriod.start."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "subject": {"reference": "Patient/example-patient-001"},
        "performedPeriod": {"end": "2023-01-02T00:00:00Z"},  # Missing start
        "partOf": [{"reference": "Procedure/example-plan"}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("performedPeriod.start is required" in i.message for i in issues)


def test_missing_performed_period_end():
    """Test for the presence of performedPeriod.end."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "subject": {"reference": "Patient/example-patient-001"},
        "performedPeriod": {"start": "2023-01-01T00:00:00Z"},  # Missing end
        "partOf": [{"reference": "Procedure/example-plan"}],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("performedPeriod.end is required" in i.message for i in issues)


# -----------------------------
# PARTOF
# -----------------------------
def test_missing_part_of():
    """Test for the presence of partOf."""
    data = {
        "resourceType": "Procedure",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "subject": {"reference": "Patient/example-patient-001"},
        "performedPeriod": {"start": "2023-01-01T00:00:00Z", "end": "2023-01-02T00:00:00Z"},
        # Missing partOf
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatedPlan(**data)

    issues = exc.value.issues
    assert any("partOf is required" in i.message for i in issues)
