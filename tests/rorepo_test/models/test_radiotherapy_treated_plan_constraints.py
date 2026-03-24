"""Testing the constraints from codex using pytest for RadiotherapyTreatedPlan."""

import copy
import pytest
from pydantic import ValidationError
from rorepo.models.RadiotherapyTreatedPlan_model import RadiotherapyTreatedPlan


"""
Tests for radiotherapy treated plan constraints.
"""


BASE_TREATED_PLAN = {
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
    "partOf": [{"reference": "Procedure/example-plan"}],
}


# -----------------------------
# META.PROFILE
# -----------------------------
def test_missing_codex_profile():
    """Test for the presence of META.profile."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    del data["meta"]["profile"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("meta.profile must include the Codex RT profile" in e["msg"] for e in errors)


# -----------------------------
# STATUS
# -----------------------------
def test_missing_status():
    """Test for the presence of status."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    del data["status"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("status is required" in e["msg"] for e in errors)


# -----------------------------
# CODE
# -----------------------------
def test_missing_code():
    """Test for the presence of code."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    del data["code"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("code is required" in e["msg"] for e in errors)


def test_missing_code_coding():
    """Test for the presence of code.coding."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    data["code"] = {}

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("code.coding is required" in e["msg"] for e in errors)


# -----------------------------
# SUBJECT
# -----------------------------
def test_missing_subject():
    """Test for the presence of subject."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    del data["subject"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("subject is required" in e["msg"] for e in errors)


def test_invalid_subject_reference():
    """Test for subject referencing Patient."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    data["subject"]["reference"] = "Location/example-location"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("subject must reference a Patient" in e["msg"] for e in errors)


# -----------------------------
# PERFORMEDPERIOD
# -----------------------------
def test_missing_performed_period():
    """Test for the presence of performedPeriod."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    del data["performedPeriod"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("performedPeriod is required" in e["msg"] for e in errors)


def test_missing_performed_period_start():
    """Test for the presence of performedPeriod.start."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    del data["performedPeriod"]["start"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("performedPeriod.start is required" in e["msg"] for e in errors)


def test_missing_performed_period_end():
    """Test for the presence of performedPeriod.end."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    del data["performedPeriod"]["end"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("performedPeriod.end is required" in e["msg"] for e in errors)


# -----------------------------
# PARTOF
# -----------------------------
def test_missing_part_of():
    """Test for the presence of partOf."""
    data = copy.deepcopy(BASE_TREATED_PLAN)
    del data["partOf"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatedPlan(**data)

    errors = exc.value.errors()
    assert any("partOf is required" in e["msg"] for e in errors)


# -----------------------------
# VALID TREATED PLAN
# -----------------------------
def test_valid_radiotherapy_treated_plan():
    """Test that a fully valid radiotherapy treated plan is accepted."""
    data = copy.deepcopy(BASE_TREATED_PLAN)

    # Should not raise any exception
    plan = RadiotherapyTreatedPlan(**data)
    assert plan.status == "completed"
    assert plan.subject.reference == "Patient/example-patient-001"
