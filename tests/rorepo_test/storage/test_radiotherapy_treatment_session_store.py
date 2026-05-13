"""Test suite for radiotherapy treatment session storage layer."""

import asyncio
import pytest
from uuid import uuid4
from rorepo.models.RadiotherapyTreatmentSession_model import RadiotherapyTreatmentSession
from rorepo.storage import radiotherapy_treatment_session_store
from rorepo.helpers.fhir_utils import ValidationError


def test_save_radiotherapy_treatment_session(setup_test_db):
    """Test saving a new radiotherapy treatment session to the database."""
    session_id = str(uuid4())
    patient_id = str(uuid4())
    location_id = str(uuid4())

    session_data = {
        "resourceType": "Encounter",
        "id": session_id,
        "class": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"}]}],
        "status": "in-progress",
        "type": [{"coding": [{"system": "http://snomed.info/sct", "code": "108290001"}]}],
        "serviceType": [{"concept": {"coding": [{"system": "http://snomed.info/sct", "code": "127787004"}]}}],
        "basedOn": [],
        "period": {"start": "2026-06-01T10:00:00Z", "end": "2026-06-01T10:30:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "location": [{"location": {"reference": f"Location/{location_id}"}}],
    }

    session = RadiotherapyTreatmentSession(**session_data)
    result = asyncio.run(radiotherapy_treatment_session_store.save_radiotherapy_treatment_session(session_id, session))

    assert result.id == session_id
    assert result.status == "in-progress"


def test_read_radiotherapy_treatment_session(setup_test_db):
    """Test reading a radiotherapy treatment session from the database."""
    session_id = str(uuid4())
    patient_id = str(uuid4())
    location_id = str(uuid4())

    session_data = {
        "resourceType": "Encounter",
        "id": session_id,
        "class": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"}]}],
        "status": "finished",
        "type": [{"coding": [{"system": "http://snomed.info/sct", "code": "108290001"}]}],
        "serviceType": [{"concept": {"coding": [{"system": "http://snomed.info/sct", "code": "127787004"}]}}],
        "basedOn": [],
        "period": {"start": "2026-06-02T09:00:00Z", "end": "2026-06-02T09:30:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "location": [{"location": {"reference": f"Location/{location_id}"}}],
    }

    session = RadiotherapyTreatmentSession(**session_data)
    asyncio.run(radiotherapy_treatment_session_store.save_radiotherapy_treatment_session(session_id, session))

    # Now read it back
    result = asyncio.run(radiotherapy_treatment_session_store.read_radiotherapy_treatment_session(session_id))

    assert result["id"] == session_id
    assert result["status"] == "finished"


def test_update_radiotherapy_treatment_session(setup_test_db):
    """Test updating an existing radiotherapy treatment session."""
    session_id = str(uuid4())
    patient_id = str(uuid4())
    location_id = str(uuid4())

    session_data = {
        "resourceType": "Encounter",
        "id": session_id,
        "class": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"}]}],
        "status": "in-progress",
        "type": [{"coding": [{"system": "http://snomed.info/sct", "code": "108290001"}]}],
        "serviceType": [{"concept": {"coding": [{"system": "http://snomed.info/sct", "code": "127787004"}]}}],
        "basedOn": [],
        "period": {"start": "2026-06-03T10:00:00Z", "end": "2026-06-03T10:30:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "location": [{"location": {"reference": f"Location/{location_id}"}}],
    }

    session = RadiotherapyTreatmentSession(**session_data)
    asyncio.run(radiotherapy_treatment_session_store.save_radiotherapy_treatment_session(session_id, session))

    # Update session status
    session_data["status"] = "finished"
    updated_session = RadiotherapyTreatmentSession(**session_data)

    result = asyncio.run(
        radiotherapy_treatment_session_store.update_radiotherapy_treatment_session(session_id, updated_session)
    )

    assert result.status == "finished"


def test_delete_radiotherapy_treatment_session(setup_test_db):
    """Test deleting a radiotherapy treatment session from the database."""
    session_id = str(uuid4())
    patient_id = str(uuid4())
    location_id = str(uuid4())

    session_data = {
        "resourceType": "Encounter",
        "id": session_id,
        "class": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"}]}],
        "status": "planned",
        "type": [{"coding": [{"system": "http://snomed.info/sct", "code": "108290001"}]}],
        "serviceType": [{"concept": {"coding": [{"system": "http://snomed.info/sct", "code": "127787004"}]}}],
        "basedOn": [],
        "period": {"start": "2026-06-04T14:00:00Z", "end": "2026-06-04T14:30:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "location": [{"location": {"reference": f"Location/{location_id}"}}],
    }

    session = RadiotherapyTreatmentSession(**session_data)
    asyncio.run(radiotherapy_treatment_session_store.save_radiotherapy_treatment_session(session_id, session))

    # Delete session
    asyncio.run(radiotherapy_treatment_session_store.delete_radiotherapy_treatment_session(session_id))

    # Verify session is deleted by attempting to read
    with pytest.raises(ValidationError):
        asyncio.run(radiotherapy_treatment_session_store.read_radiotherapy_treatment_session(session_id))


def test_read_nonexistent_radiotherapy_treatment_session(setup_test_db):
    """Test reading a radiotherapy treatment session that doesn't exist."""
    session_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(radiotherapy_treatment_session_store.read_radiotherapy_treatment_session(session_id))

    assert "RadiotherapyTreatmentSession not found" in str(exc_info.value)


def test_update_nonexistent_radiotherapy_treatment_session(setup_test_db):
    """Test updating a radiotherapy treatment session that doesn't exist."""
    session_id = str(uuid4())
    patient_id = str(uuid4())
    location_id = str(uuid4())

    session_data = {
        "resourceType": "Encounter",
        "id": session_id,
        "class": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"}]}],
        "status": "in-progress",
        "type": [{"coding": [{"system": "http://snomed.info/sct", "code": "108290001"}]}],
        "serviceType": [{"concept": {"coding": [{"system": "http://snomed.info/sct", "code": "127787004"}]}}],
        "basedOn": [],
        "period": {"start": "2026-06-05T11:00:00Z", "end": "2026-06-05T11:30:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "location": [{"location": {"reference": f"Location/{location_id}"}}],
    }

    session = RadiotherapyTreatmentSession(**session_data)

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(radiotherapy_treatment_session_store.update_radiotherapy_treatment_session(session_id, session))

    assert "RadiotherapyTreatmentSession not found" in str(exc_info.value)


def test_delete_nonexistent_radiotherapy_treatment_session(setup_test_db):
    """Test deleting a radiotherapy treatment session that doesn't exist."""
    session_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(radiotherapy_treatment_session_store.delete_radiotherapy_treatment_session(session_id))

    assert "RadiotherapyTreatmentSession not found" in str(exc_info.value)


def test_radiotherapy_treatment_session_with_multiple_locations(setup_test_db):
    """Test saving a radiotherapy treatment session with location information."""
    session_id = str(uuid4())
    patient_id = str(uuid4())
    location_id = str(uuid4())

    session_data = {
        "resourceType": "Encounter",
        "id": session_id,
        "class": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"}]}],
        "status": "arrived",
        "type": [{"coding": [{"system": "http://snomed.info/sct", "code": "108290001"}]}],
        "serviceType": [{"concept": {"coding": [{"system": "http://snomed.info/sct", "code": "127787004"}]}}],
        "basedOn": [],
        "period": {"start": "2026-06-06T13:00:00Z", "end": "2026-06-06T13:30:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "location": [{"location": {"reference": f"Location/{location_id}"}}],
    }

    session = RadiotherapyTreatmentSession(**session_data)
    result = asyncio.run(radiotherapy_treatment_session_store.save_radiotherapy_treatment_session(session_id, session))

    assert result.id == session_id
    assert result.location is not None


def test_radiotherapy_treatment_session_status_transitions(setup_test_db):
    """Test status transitions for radiotherapy treatment sessions."""
    session_id = str(uuid4())
    patient_id = str(uuid4())
    location_id = str(uuid4())

    # Create session with planned status
    session_data = {
        "resourceType": "Encounter",
        "id": session_id,
        "class": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"}]}],
        "status": "planned",
        "type": [{"coding": [{"system": "http://snomed.info/sct", "code": "108290001"}]}],
        "serviceType": [{"concept": {"coding": [{"system": "http://snomed.info/sct", "code": "127787004"}]}}],
        "basedOn": [],
        "period": {"start": "2026-06-07T10:00:00Z", "end": "2026-06-07T10:30:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "location": [{"location": {"reference": f"Location/{location_id}"}}],
    }

    session = RadiotherapyTreatmentSession(**session_data)
    asyncio.run(radiotherapy_treatment_session_store.save_radiotherapy_treatment_session(session_id, session))

    # Transition to arrived
    session_data["status"] = "arrived"
    updated_session = RadiotherapyTreatmentSession(**session_data)
    asyncio.run(radiotherapy_treatment_session_store.update_radiotherapy_treatment_session(session_id, updated_session))

    # Transition to in-progress
    session_data["status"] = "in-progress"
    updated_session = RadiotherapyTreatmentSession(**session_data)
    asyncio.run(radiotherapy_treatment_session_store.update_radiotherapy_treatment_session(session_id, updated_session))

    # Transition to finished
    session_data["status"] = "finished"
    updated_session = RadiotherapyTreatmentSession(**session_data)
    result = asyncio.run(
        radiotherapy_treatment_session_store.update_radiotherapy_treatment_session(session_id, updated_session)
    )

    assert result.status == "finished"
