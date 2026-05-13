"""Test suite for service request storage layer."""

import asyncio
import pytest
from uuid import uuid4
from rorepo.models.service_request_model import CustomServiceRequest
from rorepo.storage import service_request_store
from rorepo.helpers.fhir_utils import ValidationError


def test_save_service_request(setup_test_db):
    """Test saving a new service request to the database."""
    service_request_id = str(uuid4())
    patient_id = str(uuid4())

    service_request_data = {
        "resourceType": "ServiceRequest",
        "id": service_request_id,
        "intent": "order",
        "status": "active",
        "subject": {"reference": f"Patient/{patient_id}"},
        "code": {"concept": {"coding": [{"system": "http://loinc.org", "code": "71020-1", "display": "Radiotherapy"}]}},
    }

    service_request = CustomServiceRequest(**service_request_data)
    result = asyncio.run(service_request_store.save_service_request(service_request_id, service_request))

    assert result.id == service_request_id
    assert result.status == "active"


def test_get_service_request_by_id(setup_test_db):
    """Test retrieving a service request by ID."""
    service_request_id = str(uuid4())
    patient_id = str(uuid4())

    service_request_data = {
        "resourceType": "ServiceRequest",
        "id": service_request_id,
        "intent": "order",
        "status": "draft",
        "subject": {"reference": f"Patient/{patient_id}"},
        "code": {"concept": {"coding": [{"system": "http://loinc.org", "code": "71020-1", "display": "Radiotherapy"}]}},
    }

    service_request = CustomServiceRequest(**service_request_data)
    asyncio.run(service_request_store.save_service_request(service_request_id, service_request))

    # Now read it back
    result = asyncio.run(service_request_store.get_service_request_by_id(service_request_id))

    assert result["id"] == service_request_id
    assert result["status"] == "draft"


def test_update_service_request(setup_test_db):
    """Test updating an existing service request."""
    service_request_id = str(uuid4())
    patient_id = str(uuid4())

    service_request_data = {
        "resourceType": "ServiceRequest",
        "id": service_request_id,
        "intent": "order",
        "status": "active",
        "subject": {"reference": f"Patient/{patient_id}"},
        "code": {"concept": {"coding": [{"system": "http://loinc.org", "code": "71020-1", "display": "Radiotherapy"}]}},
    }

    service_request = CustomServiceRequest(**service_request_data)
    asyncio.run(service_request_store.save_service_request(service_request_id, service_request))

    # Update service request status
    service_request_data["status"] = "completed"
    updated_service_request = CustomServiceRequest(**service_request_data)

    result = asyncio.run(service_request_store.update_service_request(service_request_id, updated_service_request))

    assert result.status == "completed"


def test_delete_service_request(setup_test_db):
    """Test deleting a service request from the database."""
    service_request_id = str(uuid4())
    patient_id = str(uuid4())

    service_request_data = {
        "resourceType": "ServiceRequest",
        "id": service_request_id,
        "intent": "order",
        "status": "active",
        "subject": {"reference": f"Patient/{patient_id}"},
        "code": {"concept": {"coding": [{"system": "http://loinc.org", "code": "71020-1", "display": "Radiotherapy"}]}},
    }

    service_request = CustomServiceRequest(**service_request_data)
    asyncio.run(service_request_store.save_service_request(service_request_id, service_request))

    # Delete service request
    asyncio.run(service_request_store.delete_service_request(service_request_id))

    # Verify service request is deleted by attempting to read
    with pytest.raises(ValidationError):
        asyncio.run(service_request_store.get_service_request_by_id(service_request_id))


def test_check_service_request_exists(setup_test_db):
    """Test checking if a service request exists."""
    service_request_id = str(uuid4())
    patient_id = str(uuid4())

    service_request_data = {
        "resourceType": "ServiceRequest",
        "id": service_request_id,
        "intent": "order",
        "status": "active",
        "subject": {"reference": f"Patient/{patient_id}"},
        "code": {"concept": {"coding": [{"system": "http://loinc.org", "code": "71020-1", "display": "Radiotherapy"}]}},
    }

    service_request = CustomServiceRequest(**service_request_data)
    asyncio.run(service_request_store.save_service_request(service_request_id, service_request))

    # Check if service request exists
    exists = asyncio.run(service_request_store.check_service_request_exists(service_request_id))

    assert exists is True


def test_check_nonexistent_service_request(setup_test_db):
    """Test checking a nonexistent service request."""
    service_request_id = str(uuid4())

    exists = asyncio.run(service_request_store.check_service_request_exists(service_request_id))

    assert exists is False


def test_get_nonexistent_service_request(setup_test_db):
    """Test reading a service request that doesn't exist."""
    service_request_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(service_request_store.get_service_request_by_id(service_request_id))

    assert "ServiceRequest not found" in str(exc_info.value)


def test_update_nonexistent_service_request(setup_test_db):
    """Test updating a service request that doesn't exist."""
    service_request_id = str(uuid4())
    patient_id = str(uuid4())

    service_request_data = {
        "resourceType": "ServiceRequest",
        "id": service_request_id,
        "intent": "order",
        "status": "active",
        "subject": {"reference": f"Patient/{patient_id}"},
        "code": {"concept": {"coding": [{"system": "http://loinc.org", "code": "71020-1", "display": "Radiotherapy"}]}},
    }

    service_request = CustomServiceRequest(**service_request_data)

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(service_request_store.update_service_request(service_request_id, service_request))

    assert "ServiceRequest not found" in str(exc_info.value)


def test_service_request_with_based_on_reference(setup_test_db):
    """Test saving a service request with basedOn reference."""
    service_request_id = str(uuid4())
    based_on_id = str(uuid4())
    patient_id = str(uuid4())

    service_request_data = {
        "resourceType": "ServiceRequest",
        "id": service_request_id,
        "intent": "order",
        "status": "active",
        "subject": {"reference": f"Patient/{patient_id}"},
        "basedOn": [{"reference": f"ServiceRequest/{based_on_id}"}],
        "code": {"concept": {"coding": [{"system": "http://loinc.org", "code": "71020-1", "display": "Radiotherapy"}]}},
    }

    service_request = CustomServiceRequest(**service_request_data)
    result = asyncio.run(service_request_store.save_service_request(service_request_id, service_request))

    assert result.id == service_request_id
    assert result.basedOn is not None
