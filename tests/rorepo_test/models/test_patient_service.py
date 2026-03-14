"""Tests for the Patient service layer."""

import asyncio
import pytest
from unittest.mock import AsyncMock, patch
from pydantic import ValidationError

from rorepo.models.patient_model import USCorePatient
from rorepo.service import patient_service


# A valid payload to create a patient object for our tests
VALID_PATIENT_DATA = {
    "resourceType": "Patient",
    "identifier": [{"system": "http://hospital.org/mrn", "value": "12345"}],
    "name": [{"family": "Test", "given": ["Patient"]}],
    "gender": "male",
    "birthDate": "1980-01-01",
}


@patch("rorepo.service.patient_service.patient_store.save_patient", new_callable=AsyncMock)
@patch("rorepo.service.patient_service.PatientTable.select", new_callable=AsyncMock)
def test_create_patient_database_error(mock_select, mock_save_patient):
    """Test that a database exception during create_patient raises a ValidationError."""
    # 1. Force the mocked store function to raise a generic Exception
    mock_select.return_value = []
    mock_save_patient.side_effect = Exception("Simulated DB connection lost")

    # 2. Prepare a valid resource
    resource = USCorePatient(**VALID_PATIENT_DATA)

    # 3. Call the service and expect a Pydantic ValidationError (which translates to 422/OperationOutcome in your API)
    with pytest.raises(ValidationError) as exc:
        asyncio.run(patient_service.create_patient(resource))

    # 4. Verify that the caught error contains our simulated database error message
    errors = exc.value.errors()
    # Pydantic validation errors store the custom message in the 'ctx' dictionary under 'error'
    error_messages = [e.get("ctx", {}).get("error", "") for e in errors]
    assert any("Simulated DB connection lost" in msg for msg in error_messages)


@patch("rorepo.service.patient_service.PatientTable.select", new_callable=AsyncMock)
def test_create_patient_duplicate_mrn(mock_select):
    """Test that creating a patient with an existing MRN raises a ValidationError."""
    # 1. Mock the database to return an existing patient with the same MRN
    mock_select.return_value = [
        {
            "id": "some-uuid",
            "data": '{"resourceType": "Patient", "identifier": [{"system": '
            '"http://hospital.org/mrn", "value": "12345"}]}',
        }
    ]

    # 2. Prepare a valid resource with the duplicate MRN
    resource = USCorePatient(**VALID_PATIENT_DATA)

    # 3. Call the service and expect a Pydantic ValidationError
    with pytest.raises(ValidationError) as exc:
        asyncio.run(patient_service.create_patient(resource))

    # 4. Verify that the caught error contains our duplicate MRN error message
    errors = exc.value.errors()
    error_messages = [e.get("ctx", {}).get("error", "") for e in errors]
    assert any("already exists" in msg for msg in error_messages)
