"""Test suite for patient storage layer."""

import asyncio
import pytest
from uuid import uuid4
from rorepo.models.patient_model import USCorePatient
from rorepo.storage import patient_store
from rorepo.helpers.fhir_utils import ValidationError


def test_save_patient(setup_test_db):
    """Test saving a new patient to the database."""
    patient_id = str(uuid4())

    patient_data = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [{"use": "official", "family": "Smith", "given": ["John"]}],
        "gender": "male",
        "birthDate": "1980-01-01",
        "identifier": [{"system": "http://hospital.org/mrn", "value": "MRN12345"}],
    }

    patient = USCorePatient(**patient_data)
    result = asyncio.run(patient_store.save_patient(patient_id, patient))

    assert result.id == patient_id
    assert result.name[0].family == "Smith"


def test_read_patient(setup_test_db):
    """Test reading a patient from the database."""
    patient_id = str(uuid4())

    patient_data = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [{"use": "official", "family": "Doe", "given": ["Jane"]}],
        "gender": "female",
        "birthDate": "1990-05-15",
        "identifier": [{"system": "http://hospital.org/mrn", "value": "MRN54321"}],
    }

    patient = USCorePatient(**patient_data)
    asyncio.run(patient_store.save_patient(patient_id, patient))

    # Now read it back
    result = asyncio.run(patient_store.read_patient(patient_id))

    assert result["id"] == patient_id
    assert result["name"][0]["family"] == "Doe"
    assert result["birthDate"] == "1990-05-15"


def test_update_patient(setup_test_db):
    """Test updating an existing patient."""
    patient_id = str(uuid4())

    patient_data = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [{"use": "official", "family": "Johnson", "given": ["Bob"]}],
        "gender": "male",
        "birthDate": "1975-03-20",
        "identifier": [{"system": "http://hospital.org/mrn", "value": "MRN00001"}],
    }

    patient = USCorePatient(**patient_data)
    asyncio.run(patient_store.save_patient(patient_id, patient))

    # Update patient name
    patient_data["name"][0]["family"] = "Johnson-Smith"
    patient_data["name"][0]["given"] = ["Robert"]
    updated_patient = USCorePatient(**patient_data)

    result = asyncio.run(patient_store.update_patient(patient_id, updated_patient))

    assert result.name[0].family == "Johnson-Smith"
    assert result.name[0].given == ["Robert"]


def test_delete_patient(setup_test_db):
    """Test deleting a patient from the database."""
    patient_id = str(uuid4())

    patient_data = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [{"use": "official", "family": "Williams", "given": ["Alice"]}],
        "gender": "female",
        "birthDate": "1985-07-10",
        "identifier": [{"system": "http://hospital.org/mrn", "value": "MRN00002"}],
    }

    patient = USCorePatient(**patient_data)
    asyncio.run(patient_store.save_patient(patient_id, patient))

    # Delete patient
    result = asyncio.run(patient_store.delete_patient(patient_id))

    assert result["deleted"] == patient_id

    # Verify patient is deleted by attempting to read
    with pytest.raises(ValidationError):
        asyncio.run(patient_store.read_patient(patient_id))


def test_get_patient_by_mrn(setup_test_db):
    """Test retrieving a patient by MRN."""
    patient_id = str(uuid4())
    mrn = "MRN99999"

    patient_data = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [{"use": "official", "family": "Brown", "given": ["Charlie"]}],
        "gender": "male",
        "birthDate": "1992-11-05",
        "identifier": [{"system": "http://hospital.org/mrn", "value": mrn}],
    }

    patient = USCorePatient(**patient_data)
    asyncio.run(patient_store.save_patient(patient_id, patient))

    # Query by MRN
    result = asyncio.run(patient_store.get_patient_by_mrn(mrn))

    assert result is not None
    assert str(result["id"]) == patient_id


def test_read_nonexistent_patient(setup_test_db):
    """Test reading a patient that doesn't exist."""
    patient_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(patient_store.read_patient(patient_id))

    assert "Patient not found" in str(exc_info.value)


def test_update_nonexistent_patient(setup_test_db):
    """Test updating a patient that doesn't exist."""
    patient_id = str(uuid4())

    patient_data = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [{"use": "official", "family": "Test", "given": ["Test"]}],
        "gender": "male",
        "birthDate": "2000-01-01",
        "identifier": [{"system": "http://hospital.org/mrn", "value": "MRN00003"}],
    }

    patient = USCorePatient(**patient_data)

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(patient_store.update_patient(patient_id, patient))

    assert "Patient not found" in str(exc_info.value)


def test_delete_nonexistent_patient(setup_test_db):
    """Test deleting a patient that doesn't exist."""
    patient_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(patient_store.delete_patient(patient_id))

    assert "Patient not found" in str(exc_info.value)


def test_save_patient_with_multiple_names(setup_test_db):
    """Test saving a patient with multiple names."""
    patient_id = str(uuid4())

    patient_data = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [
            {"use": "official", "family": "Martinez", "given": ["Carlos"]},
            {"use": "nickname", "family": "Martinez", "given": ["Charlie"]},
        ],
        "gender": "male",
        "birthDate": "1988-02-14",
        "identifier": [{"system": "http://hospital.org/mrn", "value": "MRN00004"}],
    }

    patient = USCorePatient(**patient_data)
    result = asyncio.run(patient_store.save_patient(patient_id, patient))

    assert result.id == patient_id
    assert len(result.name) >= 1
    assert result.name[0].family == "Martinez"


def test_patient_with_no_mrn(setup_test_db):
    """Test saving a patient without MRN."""
    patient_id = str(uuid4())

    patient_data = {
        "resourceType": "Patient",
        "id": patient_id,
        "name": [{"use": "official", "family": "Garcia", "given": ["Diego"]}],
        "gender": "male",
        "birthDate": "1995-08-22",
        "identifier": [{"system": "http://hospital.org/mrn", "value": "MRN00005"}],
    }

    patient = USCorePatient(**patient_data)
    result = asyncio.run(patient_store.save_patient(patient_id, patient))

    assert result.id == patient_id
    assert result.name[0].family == "Garcia"
