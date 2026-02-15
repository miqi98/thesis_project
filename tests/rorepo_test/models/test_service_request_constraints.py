"""Testing the constraints for ServiceRequest model using pytest."""

import pytest
from rorepo.models.service_request_model import CustomServiceRequest
from rorepo.helpers.fhir_utils import ValidationException


# -----------------------------
# INTENT
# -----------------------------
def test_missing_intent():
    """Test that intent is required."""
    data = {
        "resourceType": "ServiceRequest",
        "status": "active",
        "subject": {"reference": "Patient/example-patient-001"},
        "code": {
            "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
        },
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["intent"] for i in issues)
    assert any("intent is required" in i.message for i in issues)


def test_invalid_intent():
    """Test that intent must be one of the allowed values."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "invalid-intent",  # Invalid intent
        "status": "active",
        "subject": {"reference": "Patient/example-patient-001"},
        "code": {
            "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
        },
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["intent"] for i in issues)
    assert any("intent must be one of" in i.message for i in issues)


# -----------------------------
# STATUS
# -----------------------------
def test_missing_status():
    """Test that status is required."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "order",
        "subject": {"reference": "Patient/example-patient-001"},
        "code": {
            "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
        },
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["status"] for i in issues)
    assert any("status is required" in i.message for i in issues)


def test_invalid_status():
    """Test that status must be one of the allowed values."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "order",
        "status": "invalid-status",  # Invalid status
        "subject": {"reference": "Patient/example-patient-001"},
        "code": {
            "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
        },
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["status"] for i in issues)
    assert any("status must be one of" in i.message for i in issues)


# -----------------------------
# SUBJECT
# -----------------------------
def test_missing_subject():
    """Test that subject is required."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "order",
        "status": "active",
        "code": {
            "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
        },
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["subject"] for i in issues)
    assert any("subject is required" in i.message for i in issues)


def test_subject_not_patient():
    """Test that subject must reference a Patient."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "order",
        "status": "active",
        "subject": {"reference": "Practitioner/example-practitioner-001"},  # Not a Patient
        "code": {
            "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
        },
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["subject"] for i in issues)
    assert any("must reference a Patient" in i.message for i in issues)


# -----------------------------
# CODE
# -----------------------------
def test_missing_code():
    """Test that code is required."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "order",
        "status": "active",
        "subject": {"reference": "Patient/example-patient-001"},
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["code"] for i in issues)
    assert any("code is required" in i.message for i in issues)


def test_missing_code_coding():
    """Test that code.concept.coding is required."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "order",
        "status": "active",
        "subject": {"reference": "Patient/example-patient-001"},
        "code": {
            "concept": {}  # Missing coding
        },
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["code"] for i in issues)
    assert any("code.coding is required" in i.message for i in issues)


def test_empty_code_coding():
    """Test that code.concept.coding cannot be empty."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "order",
        "status": "active",
        "subject": {"reference": "Patient/example-patient-001"},
        "code": {
            "concept": {
                "coding": []  # Empty coding list
            }
        },
    }

    with pytest.raises(ValidationException) as exc:
        CustomServiceRequest(**data)

    issues = exc.value.issues
    assert any(i.location == ["code"] for i in issues)
    assert any("code.coding is required" in i.message for i in issues)


# -----------------------------
# VALID SERVICE REQUEST
# -----------------------------
def test_valid_service_request():
    """Test that a valid service request is accepted."""
    data = {
        "resourceType": "ServiceRequest",
        "intent": "order",
        "status": "active",
        "subject": {"reference": "Patient/example-patient-001"},
        "code": {
            "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
        },
    }

    # Should not raise any exception
    service_request = CustomServiceRequest(**data)
    assert service_request.intent == "order"
    assert service_request.status == "active"
    assert service_request.subject.reference == "Patient/example-patient-001"


def test_valid_service_request_with_all_intents():
    """Test all valid intent values."""
    valid_intents = ["order", "plan", "original-order", "reflex-order", "filler-order", "instance-order"]

    for intent in valid_intents:
        # Skip 'plan' intent as it delegates to RadiotherapyTreatmentPlan
        if intent == "plan":
            continue

        data = {
            "resourceType": "ServiceRequest",
            "intent": intent,
            "status": "active",
            "subject": {"reference": "Patient/example-patient-001"},
            "code": {
                "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
            },
        }

        # Should not raise any exception
        service_request = CustomServiceRequest(**data)
        assert service_request.intent == intent


def test_valid_service_request_with_all_statuses():
    """Test all valid status values."""
    valid_statuses = ["draft", "active", "on-hold", "revoked", "completed", "entered-in-error", "unknown"]

    for status in valid_statuses:
        data = {
            "resourceType": "ServiceRequest",
            "intent": "order",
            "status": status,
            "subject": {"reference": "Patient/example-patient-001"},
            "code": {
                "concept": {"coding": [{"system": "http://snomed.info/sct", "code": "363679005", "display": "Imaging"}]}
            },
        }

        # Should not raise any exception
        service_request = CustomServiceRequest(**data)
        assert service_request.status == status
