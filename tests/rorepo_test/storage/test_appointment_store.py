"""Test suite for appointment storage layer."""

import asyncio
from uuid import uuid4

import pytest

from rorepo.helpers.fhir_utils import ValidationError
from rorepo.models.Appointment_model import SMRTAppointment
from rorepo.storage import appointment_store


def _patient_device_participants(patient_id: str, device_id: str):
    return [
        {"status": "confirmed", "actor": {"reference": f"Patient/{patient_id}"}},
        {"status": "confirmed", "actor": {"reference": f"Device/{device_id}"}},
    ]


def test_save_appointment(setup_test_db):
    """Test saving a new appointment to the database."""
    appointment_id = str(uuid4())
    patient_id = str(uuid4())
    device_id = str(uuid4())

    appointment_data = {
        "resourceType": "Appointment",
        "id": appointment_id,
        "status": "booked",
        "start": "2026-06-01T10:00:00Z",
        "end": "2026-06-01T11:00:00Z",
        "participant": _patient_device_participants(patient_id, device_id),
    }

    appointment = SMRTAppointment(**appointment_data)
    result, status_code = asyncio.run(appointment_store.save_appointment(appointment_id, appointment))

    assert result.id == appointment_id
    assert result.status == "booked"
    assert status_code == 201


def test_read_appointment(setup_test_db):
    """Test reading an appointment from the database."""
    appointment_id = str(uuid4())
    patient_id = str(uuid4())
    device_id = str(uuid4())

    appointment_data = {
        "resourceType": "Appointment",
        "id": appointment_id,
        "status": "arrived",
        "start": "2026-06-02T14:00:00Z",
        "end": "2026-06-02T15:00:00Z",
        "participant": _patient_device_participants(patient_id, device_id),
    }

    appointment = SMRTAppointment(**appointment_data)
    asyncio.run(appointment_store.save_appointment(appointment_id, appointment))

    # Now read it back
    result = asyncio.run(appointment_store.read_appointment(appointment_id))

    assert result["id"] == appointment_id
    assert result["status"] == "arrived"


def test_update_appointment(setup_test_db):
    """Test updating an existing appointment."""
    appointment_id = str(uuid4())
    patient_id = str(uuid4())
    device_id = str(uuid4())

    appointment_data = {
        "resourceType": "Appointment",
        "id": appointment_id,
        "status": "booked",
        "start": "2026-06-03T09:00:00Z",
        "end": "2026-06-03T10:00:00Z",
        "participant": _patient_device_participants(patient_id, device_id),
    }

    appointment = SMRTAppointment(**appointment_data)
    asyncio.run(appointment_store.save_appointment(appointment_id, appointment))

    # Update appointment status
    appointment_data["status"] = "fulfilled"
    updated_appointment = SMRTAppointment(**appointment_data)

    result = asyncio.run(appointment_store.update_appointment(appointment_id, updated_appointment))

    assert result.status == "fulfilled"


def test_delete_appointment(setup_test_db):
    """Test deleting an appointment from the database."""
    appointment_id = str(uuid4())
    patient_id = str(uuid4())
    device_id = str(uuid4())

    appointment_data = {
        "resourceType": "Appointment",
        "id": appointment_id,
        "status": "booked",
        "start": "2026-06-04T11:00:00Z",
        "end": "2026-06-04T12:00:00Z",
        "participant": _patient_device_participants(patient_id, device_id),
    }

    appointment = SMRTAppointment(**appointment_data)
    asyncio.run(appointment_store.save_appointment(appointment_id, appointment))

    # Delete appointment
    asyncio.run(appointment_store.delete_appointment(appointment_id))

    # Verify appointment is deleted by attempting to read
    with pytest.raises(ValidationError):
        asyncio.run(appointment_store.read_appointment(appointment_id))


def test_check_appointment_exists(setup_test_db):
    """Test checking if an appointment exists."""
    appointment_id = str(uuid4())
    patient_id = str(uuid4())
    device_id = str(uuid4())

    appointment_data = {
        "resourceType": "Appointment",
        "id": appointment_id,
        "status": "booked",
        "start": "2026-06-05T13:00:00Z",
        "end": "2026-06-05T14:00:00Z",
        "participant": _patient_device_participants(patient_id, device_id),
    }

    appointment = SMRTAppointment(**appointment_data)
    asyncio.run(appointment_store.save_appointment(appointment_id, appointment))

    # Check if appointment exists
    result = asyncio.run(appointment_store.check_appointment(appointment_id))

    assert result is not None


def test_check_nonexistent_appointment(setup_test_db):
    """Test checking a nonexistent appointment."""
    appointment_id = str(uuid4())

    result = asyncio.run(appointment_store.check_appointment(appointment_id))

    assert result is None


def test_read_nonexistent_appointment(setup_test_db):
    """Test reading an appointment that doesn't exist."""
    appointment_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(appointment_store.read_appointment(appointment_id))

    assert "Appointment not found" in str(exc_info.value)


def test_delete_nonexistent_appointment(setup_test_db):
    """Test deleting an appointment that doesn't exist."""
    appointment_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(appointment_store.delete_appointment(appointment_id))

    assert "Appointment not found" in str(exc_info.value)


def test_search_appointments_by_patient(setup_test_db):
    """Test searching for appointments by patient."""
    patient_id = str(uuid4())
    device_id_1 = str(uuid4())
    device_id_2 = str(uuid4())

    appointment_id_1 = str(uuid4())
    appointment_id_2 = str(uuid4())

    appointment_data_1 = {
        "resourceType": "Appointment",
        "id": appointment_id_1,
        "status": "booked",
        "start": "2026-06-06T10:00:00Z",
        "end": "2026-06-06T11:00:00Z",
        "participant": _patient_device_participants(patient_id, device_id_1),
    }
    appointment_1 = SMRTAppointment(**appointment_data_1)
    asyncio.run(appointment_store.save_appointment(appointment_id_1, appointment_1))

    appointment_data_2 = {
        "resourceType": "Appointment",
        "id": appointment_id_2,
        "status": "arrived",
        "start": "2026-06-07T15:00:00Z",
        "end": "2026-06-07T16:00:00Z",
        "participant": _patient_device_participants(patient_id, device_id_2),
    }
    appointment_2 = SMRTAppointment(**appointment_data_2)
    asyncio.run(appointment_store.save_appointment(appointment_id_2, appointment_2))

    results = asyncio.run(appointment_store.search_appointments_by_patient(patient_id))
    assert len(results) >= 2


def test_appointment_with_device(setup_test_db):
    """Test saving an appointment with a device reference."""
    appointment_id = str(uuid4())
    patient_id = str(uuid4())
    device_id = str(uuid4())

    appointment_data = {
        "resourceType": "Appointment",
        "id": appointment_id,
        "status": "booked",
        "start": "2026-06-08T09:00:00Z",
        "end": "2026-06-08T10:00:00Z",
        "participant": _patient_device_participants(patient_id, device_id),
    }

    appointment = SMRTAppointment(**appointment_data)
    result, status_code = asyncio.run(appointment_store.save_appointment(appointment_id, appointment))

    assert result.id == appointment_id
    assert status_code == 201
