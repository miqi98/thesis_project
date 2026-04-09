"""Testing the constraints for ServiceRequest model using pytest."""

import copy
import pytest
from pydantic import ValidationError
from rorepo.models.service_request_model import CustomServiceRequest


BASE_SERVICE_REQUEST = {
    "resourceType": "ServiceRequest",
    "intent": "order",
    "status": "active",
    "subject": {"reference": "Patient/example-patient-001"},
    "code": {"concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}},
}


# -----------------------------
# INTENT
# -----------------------------
def test_missing_intent():
    """Test that intent is required."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    del data["intent"]

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("intent" in str(e["loc"]) for e in errors)
    assert any("intent is required" in e["msg"] for e in errors)


def test_invalid_intent():
    """Test that intent must be one of the allowed values."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    data["intent"] = "invalid-intent"

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("intent" in str(e["loc"]) for e in errors)
    assert any("intent must be one of" in e["msg"] for e in errors)


# -----------------------------
# STATUS
# -----------------------------
def test_missing_status():
    """Test that status is required."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    del data["status"]

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("status" in str(e["loc"]) for e in errors)
    assert any("status is required" in e["msg"] for e in errors)


def test_invalid_status():
    """Test that status must be one of the allowed values."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    data["status"] = "invalid-status"

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("status" in str(e["loc"]) for e in errors)
    assert any("status must be one of" in e["msg"] for e in errors)


# -----------------------------
# SUBJECT
# -----------------------------
def test_missing_subject():
    """Test that subject is required."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    del data["subject"]

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("subject" in str(e["loc"]) for e in errors)
    assert any("subject is required" in e["msg"] for e in errors)


def test_subject_not_patient():
    """Test that subject must reference a Patient."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    data["subject"]["reference"] = "Practitioner/example-practitioner-001"

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("subject" in str(e["loc"]) for e in errors)
    assert any("must reference a Patient" in e["msg"] for e in errors)


# -----------------------------
# CODE
# -----------------------------
def test_missing_code():
    """Test that code is required."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    del data["code"]

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("code" in str(e["loc"]) for e in errors)
    assert any("code is required" in e["msg"] for e in errors)


def test_missing_code_coding():
    """Test that code.concept.coding is required."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    data["code"]["concept"] = {}

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("code" in str(e["loc"]) for e in errors)
    assert any("code.coding is required" in e["msg"] for e in errors)


def test_empty_code_coding():
    """Test that code.concept.coding cannot be empty."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)
    data["code"]["concept"]["coding"] = []

    with pytest.raises(ValidationError) as exc:
        CustomServiceRequest(**data)

    errors = exc.value.errors()
    assert any("code" in str(e["loc"]) for e in errors)
    assert any("code.coding is required" in e["msg"] for e in errors)


# -----------------------------
# VALID SERVICE REQUEST
# -----------------------------
def test_valid_service_request():
    """Test that a valid service request is accepted."""
    data = copy.deepcopy(BASE_SERVICE_REQUEST)

    # Should not raise any exception
    service_request = CustomServiceRequest(**data)
    assert service_request.intent == "order"
    assert service_request.status == "active"
    assert service_request.subject.reference == "Patient/example-patient-001"


def test_valid_service_request_with_all_intents():
    """Test all valid intent values."""
    valid_intents = ["order", "plan", "original-order", "reflex-order", "filler-order", "instance-order"]

    for intent in valid_intents:
        # Skip 'filler-order' intent as it delegates to RadiotherapyTreatmentPlan
        if intent == "filler-order":
            continue

        data = copy.deepcopy(BASE_SERVICE_REQUEST)
        data["intent"] = intent

        # Should not raise any exception
        service_request = CustomServiceRequest(**data)
        assert service_request.intent == intent


def test_valid_service_request_with_all_statuses():
    """Test all valid status values."""
    valid_statuses = ["draft", "active", "on-hold", "revoked", "completed", "entered-in-error", "unknown"]

    for status in valid_statuses:
        data = copy.deepcopy(BASE_SERVICE_REQUEST)
        data["status"] = status

        # Should not raise any exception
        service_request = CustomServiceRequest(**data)
        assert service_request.status == status
