"""Testing the constraints for Appointment model using pytest."""

import pytest
from rorepo.models.Appointment_model import CustomAppointment
from rorepo.helpers.fhir_utils import ValidationException


# -----------------------------
# STATUS
# -----------------------------
def test_missing_status():
    """Test that status is required."""
    data = {
        "resourceType": "Appointment",
        "participant": [{"actor": {"reference": "Patient/example-patient-001"}, "status": "accepted"}],
        "start": "2024-01-15T10:00:00Z",
        "end": "2024-01-15T11:00:00Z",
    }

    with pytest.raises(ValidationException) as exc:
        CustomAppointment(**data)

    issues = exc.value.issues
    assert any(i.location == ["status"] for i in issues)
    assert any("status is required" in i.message for i in issues)


def test_invalid_status():
    """Test that status must be one of the allowed values."""
    data = {
        "resourceType": "Appointment",
        "status": "pending",  # Invalid status
        "participant": [{"actor": {"reference": "Patient/example-patient-001"}, "status": "accepted"}],
        "start": "2024-01-15T10:00:00Z",
        "end": "2024-01-15T11:00:00Z",
    }

    with pytest.raises(ValidationException) as exc:
        CustomAppointment(**data)

    issues = exc.value.issues
    assert any(i.location == ["status"] for i in issues)
    assert any("must be one of" in i.message for i in issues)


# -----------------------------
# PARTICIPANT
# -----------------------------
def test_missing_participant():
    """Test that participant is required."""
    data = {
        "resourceType": "Appointment",
        "status": "booked",
        "start": "2024-01-15T10:00:00Z",
        "end": "2024-01-15T11:00:00Z",
    }

    with pytest.raises(ValidationException) as exc:
        CustomAppointment(**data)

    issues = exc.value.issues
    assert any(i.location == ["participant"] for i in issues)
    assert any("participent" in i.message.lower() or "participant" in i.message.lower() for i in issues)


def test_participant_without_patient():
    """Test that participant must include a Patient reference."""
    data = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Practitioner/example-practitioner-001"}, "status": "accepted"}],
        "start": "2024-01-15T10:00:00Z",
        "end": "2024-01-15T11:00:00Z",
    }

    with pytest.raises(ValidationException) as exc:
        CustomAppointment(**data)

    issues = exc.value.issues
    assert any(i.location == ["participant"] for i in issues)
    assert any("Patient participant" in i.message for i in issues)


# -----------------------------
# START
# -----------------------------
def test_missing_start():
    """Test that start time is required."""
    data = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Patient/example-patient-001"}, "status": "accepted"}],
        "end": "2024-01-15T11:00:00Z",
    }

    with pytest.raises(ValidationException) as exc:
        CustomAppointment(**data)

    issues = exc.value.issues
    assert any(i.location == ["start"] for i in issues)
    assert any("start" in i.message for i in issues)


# -----------------------------
# END
# -----------------------------
def test_missing_end():
    """Test that end time is required."""
    data = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Patient/example-patient-001"}, "status": "accepted"}],
        "start": "2024-01-15T10:00:00Z",
    }

    with pytest.raises(ValidationException) as exc:
        CustomAppointment(**data)

    issues = exc.value.issues
    assert any(i.location == ["end"] for i in issues)
    assert any("end" in i.message for i in issues)


def test_end_before_start():
    """Test that end time must be later than start time."""
    data = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Patient/example-patient-001"}, "status": "accepted"}],
        "start": "2024-01-15T11:00:00Z",
        "end": "2024-01-15T10:00:00Z",  # End before start
    }

    with pytest.raises(ValidationException) as exc:
        CustomAppointment(**data)

    issues = exc.value.issues
    assert any("end time must be later than start time" in i.message for i in issues)


# -----------------------------
# VALID APPOINTMENT
# -----------------------------
def test_valid_appointment():
    """Test that a valid appointment is accepted."""
    data = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Patient/example-patient-001"}, "status": "accepted"}],
        "start": "2024-01-15T10:00:00Z",
        "end": "2024-01-15T11:00:00Z",
    }

    # Should not raise any exception
    appointment = CustomAppointment(**data)
    assert appointment.status == "booked"
    assert len(appointment.participant) == 1
    # FHIR converts datetime strings to datetime objects
    assert appointment.start is not None
    assert appointment.end is not None


def test_valid_appointment_with_multiple_statuses():
    """Test all valid status values."""
    valid_statuses = ["booked", "arrived", "fulfilled", "cancelled"]

    for status in valid_statuses:
        data = {
            "resourceType": "Appointment",
            "status": status,
            "participant": [{"actor": {"reference": "Patient/example-patient-001"}, "status": "accepted"}],
            "start": "2024-01-15T10:00:00Z",
            "end": "2024-01-15T11:00:00Z",
        }

        # Should not raise any exception
        appointment = CustomAppointment(**data)
        assert appointment.status == status
