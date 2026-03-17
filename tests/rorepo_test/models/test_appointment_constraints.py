"""Testing the constraints for Appointment model using pytest."""

import copy
import pytest
from pydantic import ValidationError
from rorepo.models.appointment_model import SMRTAppointment


BASE_APPOINTMENT = {
    "resourceType": "Appointment",
    "status": "booked",
    "participant": [
        {"actor": {"reference": "Patient/example-patient-001"}, "status": "accepted"},
        {"actor": {"reference": "Device/example-device-001"}, "status": "accepted"},
    ],
    "start": "2024-01-15T10:00:00Z",
    "end": "2024-01-15T11:00:00Z",
}


# -----------------------------
# STATUS
# -----------------------------
def test_missing_status():
    """Test that status is required."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    del data["status"]

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("status" in str(e["loc"]) for e in errors)
    assert any("status is required" in e["msg"] for e in errors)


def test_invalid_status():
    """Test that status must be one of the allowed values."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    data["status"] = "pending"

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("status" in str(e["loc"]) for e in errors)
    assert any("must be one of" in e["msg"] for e in errors)


# -----------------------------
# PARTICIPANT
# -----------------------------
def test_missing_participant():
    """Test that participant is required."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    del data["participant"]

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("participant" in str(e["loc"]) for e in errors)
    assert any("participent" in e["msg"].lower() or "participant" in e["msg"].lower() for e in errors)


def test_empty_participant_list():
    """Test that participant list cannot be empty."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    data["participant"] = []

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("participant" in str(e["loc"]) for e in errors)


def test_participant_without_patient():
    """Test that participant must include a Patient reference."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    # Remove the Patient participant
    data["participant"] = [p for p in data["participant"] if not p["actor"]["reference"].startswith("Patient/")]

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("actor" in str(e["loc"]) for e in errors)
    assert any("Patient participant" in e["msg"] for e in errors)


def test_participant_without_device():
    """Test that participant must include a Device reference."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    # Remove the Device participant
    data["participant"] = [p for p in data["participant"] if not p["actor"]["reference"].startswith("Device/")]

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("actor" in str(e["loc"]) for e in errors)
    assert any("device participant" in e["msg"].lower() for e in errors)


def test_participant_missing_actor():
    """Test validation when a participant is missing its actor reference."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    # Remove actor from the first participant
    del data["participant"][0]["actor"]

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("Patient participant" in e["msg"] or "device participant" in e["msg"].lower() for e in errors)


# -----------------------------
# START
# -----------------------------
def test_missing_start():
    """Test that start time is required."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    del data["start"]

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("start" in str(e["loc"]) for e in errors)
    assert any("start" in e["msg"] for e in errors)


# -----------------------------
# END
# -----------------------------
def test_missing_end():
    """Test that end time is required."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    del data["end"]

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("end" in str(e["loc"]) for e in errors)
    assert any("end" in e["msg"] for e in errors)


def test_end_before_start():
    """Test that end time must be later than start time."""
    data = copy.deepcopy(BASE_APPOINTMENT)
    data["start"] = "2024-01-15T11:00:00Z"
    data["end"] = "2024-01-15T10:00:00Z"

    with pytest.raises(ValidationError) as exc:
        SMRTAppointment(**data)

    errors = exc.value.errors()
    assert any("end time must be later than start time" in e["msg"] for e in errors)


# -----------------------------
# VALID APPOINTMENT
# -----------------------------
def test_valid_appointment():
    """Test that a valid appointment is accepted."""
    data = copy.deepcopy(BASE_APPOINTMENT)

    # Should not raise any exception
    appointment = SMRTAppointment(**data)
    assert appointment.status == "booked"
    assert len(appointment.participant) == 2
    # FHIR converts datetime strings to datetime objects
    assert appointment.start is not None
    assert appointment.end is not None


def test_valid_appointment_with_multiple_statuses():
    """Test all valid status values."""
    valid_statuses = ["booked", "arrived", "fulfilled", "cancelled"]

    for status in valid_statuses:
        data = copy.deepcopy(BASE_APPOINTMENT)
        data["status"] = status

        # Should not raise any exception
        appointment = SMRTAppointment(**data)
        assert appointment.status == status
