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


class FakeQuery:
    """Un faux constructeur de requêtes Piccolo pour mocker proprement l'asynchrone."""

    def __init__(self, result=None, error=None):
        """Initialize the FakeQuery with an expected result or an error to raise."""
        self._result = result
        self._error = error
        self._is_first = False

    def where(self, *args, **kwargs):
        """Mock the where clause and return self for chaining."""
        return self

    def run(self, *args, **kwargs):
        """Mock the run execution and return self for chaining."""
        return self

    def all(self, *args, **kwargs):
        """Mock the all execution and return self for chaining."""
        return self

    def get(self, *args, **kwargs):
        """Mock the get execution and return self for chaining."""
        return self

    def first(self, *args, **kwargs):
        """Mock the first execution, setting a flag to return a single item."""
        self._is_first = True
        return self

    def __await__(self):
        """Make the object awaitable, returning the configured result or raising the error."""

        async def coro():
            if self._error:
                raise self._error
            # Si le code utilise .first(), on renvoie le dictionnaire directement
            if self._is_first:
                return self._result[0] if isinstance(self._result, list) and self._result else self._result
            # Sinon, le code s'attend à recevoir une liste sur laquelle itérer
            if isinstance(self._result, dict):
                return [self._result]
            return self._result

        return coro().__await__()


@patch("rorepo.service.patient_service.PatientTable.select")
def test_create_patient_database_error(mock_select):
    """Test that a database exception during create_patient raises a ValidationError."""
    # 1. Force the mocked database query (MRN check) to raise an Exception
    mock_select.return_value = FakeQuery(error=Exception("Simulated DB connection lost"))

    # 2. Prepare a valid resource
    resource = USCorePatient(**VALID_PATIENT_DATA)

    # 3. Call the service and expect a Pydantic ValidationError (which translates to 422/OperationOutcome in your API)
    with pytest.raises(ValidationError) as exc:
        asyncio.run(patient_service.create_patient(resource))

    # 4. Verify that the caught error contains our simulated database error message
    errors = exc.value.errors()
    error_dump = str(errors)
    assert "Simulated DB connection lost" in error_dump, f"Expected DB error not found. Actual errors: {error_dump}"


@patch("rorepo.service.patient_service.PatientTable.select")
def test_create_patient_duplicate_mrn(mock_select):
    """Test that creating a patient with an existing MRN raises a ValidationError."""
    # 1. Mock the database to return an existing patient with the same MRN
    existing_patient = {
        "id": "some-uuid",
        "data": '{"resourceType": "Patient", "identifier": [{"system": "http://hospital.org/mrn", "value": "12345"}]}',
    }

    mock_select.return_value = FakeQuery(result=existing_patient)

    # 2. Prepare a valid resource with the duplicate MRN
    resource = USCorePatient(**VALID_PATIENT_DATA)

    # 3. Call the service and expect a Pydantic ValidationError
    with pytest.raises(ValidationError) as exc:
        asyncio.run(patient_service.create_patient(resource))

    # 4. Verify that the caught error contains our duplicate MRN error message
    errors = exc.value.errors()
    error_dump = str(errors)
    assert "already exists" in error_dump, f"Expected duplicate MRN error not found. Actual errors: {error_dump}"


@patch("rorepo.service.patient_service.patient_store.save_patient", new_callable=AsyncMock)
@patch("rorepo.service.patient_service.PatientTable.select")
def test_create_patient_success(mock_select, mock_save_patient):
    """Test that a patient is successfully created when the MRN is unique."""
    # 1. Mock the database to return None (MRN does not exist)
    mock_select.return_value = FakeQuery(result=None)

    # 2. Prepare a valid resource
    resource = USCorePatient(**VALID_PATIENT_DATA)

    # 3. Mock save_patient to just return the resource it was given
    mock_save_patient.return_value = resource

    # 4. Call the service
    result = asyncio.run(patient_service.create_patient(resource))

    # 5. Verify the result
    assert result is not None
    assert result.__resource_type__ == "Patient"
    mock_save_patient.assert_called_once()
