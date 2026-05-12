"""Test suite for radiotherapy treated plan storage layer."""

import asyncio
import pytest
from uuid import uuid4
from rorepo.models.RadiotherapyTreatedPlan_model import RadiotherapyTreatedPlan
from rorepo.storage import radiotherapy_treated_plan_store
from rorepo.helpers.fhir_utils import ValidationError


def test_save_radiotherapy_treated_plan(setup_test_db):
    """Test saving a new radiotherapy treated plan to the database."""
    treated_plan_id = str(uuid4())
    patient_id = str(uuid4())
    service_request_id = str(uuid4())

    treated_plan_data = {
        "resourceType": "Procedure",
        "id": treated_plan_id,
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "identifier": [
            {"use": "usual", "system": "http://hospital.org/identifiers/plan-display", "value": "Plan A"},
            {"use": "official", "system": "http://hospital.org/identifiers/plan-official", "value": treated_plan_id},
        ],
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "performedPeriod": {"start": "2026-05-01T09:00:00Z", "end": "2026-05-30T17:00:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "partOf": [{"reference": f"ServiceRequest/{service_request_id}"}],
    }

    treated_plan = RadiotherapyTreatedPlan(**treated_plan_data)
    result = asyncio.run(radiotherapy_treated_plan_store.save_radiotherapy_treated_plan(treated_plan_id, treated_plan))

    assert result.id == treated_plan_id
    assert result.status == "completed"


def test_read_radiotherapy_treated_plan(setup_test_db):
    """Test reading a radiotherapy treated plan from the database."""
    treated_plan_id = str(uuid4())
    patient_id = str(uuid4())
    service_request_id = str(uuid4())

    treated_plan_data = {
        "resourceType": "Procedure",
        "id": treated_plan_id,
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "identifier": [
            {"use": "usual", "system": "http://hospital.org/identifiers/plan-display", "value": "Plan A"},
            {"use": "official", "system": "http://hospital.org/identifiers/plan-official", "value": treated_plan_id},
        ],
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "performedPeriod": {"start": "2026-04-01T09:00:00Z", "end": "2026-04-30T17:00:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "partOf": [{"reference": f"ServiceRequest/{service_request_id}"}],
    }

    treated_plan = RadiotherapyTreatedPlan(**treated_plan_data)
    asyncio.run(radiotherapy_treated_plan_store.save_radiotherapy_treated_plan(treated_plan_id, treated_plan))

    # Now read it back
    result = asyncio.run(radiotherapy_treated_plan_store.read_radiotherapy_treated_plan(treated_plan_id))

    assert result["id"] == treated_plan_id
    assert result["status"] == "completed"


def test_update_radiotherapy_treated_plan(setup_test_db):
    """Test updating an existing radiotherapy treated plan."""
    treated_plan_id = str(uuid4())
    patient_id = str(uuid4())
    service_request_id = str(uuid4())

    treated_plan_data = {
        "resourceType": "Procedure",
        "id": treated_plan_id,
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "in-progress",
        "identifier": [
            {"use": "usual", "system": "http://hospital.org/identifiers/plan-display", "value": "Plan A"},
            {"use": "official", "system": "http://hospital.org/identifiers/plan-official", "value": treated_plan_id},
        ],
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "performedPeriod": {"start": "2026-06-01T09:00:00Z", "end": "2026-06-01T17:00:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "partOf": [{"reference": f"ServiceRequest/{service_request_id}"}],
    }

    treated_plan = RadiotherapyTreatedPlan(**treated_plan_data)
    asyncio.run(radiotherapy_treated_plan_store.save_radiotherapy_treated_plan(treated_plan_id, treated_plan))

    # Update treated plan to completed
    treated_plan_data["status"] = "completed"
    treated_plan_data["performedPeriod"]["end"] = "2026-06-30T17:00:00Z"
    updated_treated_plan = RadiotherapyTreatedPlan(**treated_plan_data)

    result = asyncio.run(
        radiotherapy_treated_plan_store.update_radiotherapy_treated_plan(treated_plan_id, updated_treated_plan)
    )

    assert result.status == "completed"


def test_delete_radiotherapy_treated_plan(setup_test_db):
    """Test deleting a radiotherapy treated plan from the database."""
    treated_plan_id = str(uuid4())
    patient_id = str(uuid4())
    service_request_id = str(uuid4())

    treated_plan_data = {
        "resourceType": "Procedure",
        "id": treated_plan_id,
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "identifier": [
            {"use": "usual", "system": "http://hospital.org/identifiers/plan-display", "value": "Plan A"},
            {"use": "official", "system": "http://hospital.org/identifiers/plan-official", "value": treated_plan_id},
        ],
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "performedPeriod": {"start": "2026-03-01T09:00:00Z", "end": "2026-03-31T17:00:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "partOf": [{"reference": f"ServiceRequest/{service_request_id}"}],
    }

    treated_plan = RadiotherapyTreatedPlan(**treated_plan_data)
    asyncio.run(radiotherapy_treated_plan_store.save_radiotherapy_treated_plan(treated_plan_id, treated_plan))

    # Delete treated plan
    result = asyncio.run(radiotherapy_treated_plan_store.delete_radiotherapy_treated_plan(treated_plan_id))

    assert result["deleted"] == treated_plan_id

    # Verify treated plan is deleted by attempting to read
    with pytest.raises(ValidationError):
        asyncio.run(radiotherapy_treated_plan_store.read_radiotherapy_treated_plan(treated_plan_id))


def test_read_nonexistent_radiotherapy_treated_plan(setup_test_db):
    """Test reading a radiotherapy treated plan that doesn't exist."""
    treated_plan_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(radiotherapy_treated_plan_store.read_radiotherapy_treated_plan(treated_plan_id))

    assert "RadiotherapyTreatedPlan not found" in str(exc_info.value)


def test_update_nonexistent_radiotherapy_treated_plan(setup_test_db):
    """Test updating a radiotherapy treated plan that doesn't exist."""
    treated_plan_id = str(uuid4())
    patient_id = str(uuid4())
    service_request_id = str(uuid4())

    treated_plan_data = {
        "resourceType": "Procedure",
        "id": treated_plan_id,
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "identifier": [
            {"use": "usual", "system": "http://hospital.org/identifiers/plan-display", "value": "Plan A"},
            {"use": "official", "system": "http://hospital.org/identifiers/plan-official", "value": treated_plan_id},
        ],
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "performedPeriod": {"start": "2026-02-01T09:00:00Z", "end": "2026-02-28T17:00:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "partOf": [{"reference": f"ServiceRequest/{service_request_id}"}],
    }

    treated_plan = RadiotherapyTreatedPlan(**treated_plan_data)

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(radiotherapy_treated_plan_store.update_radiotherapy_treated_plan(treated_plan_id, treated_plan))

    assert "RadiotherapyTreatedPlan not found" in str(exc_info.value)


def test_delete_nonexistent_radiotherapy_treated_plan(setup_test_db):
    """Test deleting a radiotherapy treated plan that doesn't exist."""
    treated_plan_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        asyncio.run(radiotherapy_treated_plan_store.delete_radiotherapy_treated_plan(treated_plan_id))

    assert "RadiotherapyTreatedPlan not found" in str(exc_info.value)


def test_radiotherapy_treated_plan_with_period(setup_test_db):
    """Test saving a radiotherapy treated plan with complete period."""
    treated_plan_id = str(uuid4())
    patient_id = str(uuid4())
    service_request_id = str(uuid4())

    treated_plan_data = {
        "resourceType": "Procedure",
        "id": treated_plan_id,
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "identifier": [
            {"use": "usual", "system": "http://hospital.org/identifiers/plan-display", "value": "Plan A"},
            {"use": "official", "system": "http://hospital.org/identifiers/plan-official", "value": treated_plan_id},
        ],
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "performedPeriod": {"start": "2026-01-15T08:00:00Z", "end": "2026-02-15T18:00:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "partOf": [{"reference": f"ServiceRequest/{service_request_id}"}],
    }

    treated_plan = RadiotherapyTreatedPlan(**treated_plan_data)
    result = asyncio.run(radiotherapy_treated_plan_store.save_radiotherapy_treated_plan(treated_plan_id, treated_plan))

    assert result.id == treated_plan_id
    assert result.performedPeriod is not None


def test_radiotherapy_treated_plan_part_of_reference(setup_test_db):
    """Test saving a radiotherapy treated plan with partOf reference."""
    treated_plan_id = str(uuid4())
    patient_id = str(uuid4())
    plan_id = str(uuid4())

    treated_plan_data = {
        "resourceType": "Procedure",
        "id": treated_plan_id,
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
            ]
        },
        "status": "completed",
        "identifier": [
            {"use": "usual", "system": "http://hospital.org/identifiers/plan-display", "value": "Plan A"},
            {"use": "official", "system": "http://hospital.org/identifiers/plan-official", "value": treated_plan_id},
        ],
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "1287742003"}]},
        "performedPeriod": {"start": "2026-01-01T09:00:00Z", "end": "2026-01-31T17:00:00Z"},
        "subject": {"reference": f"Patient/{patient_id}"},
        "partOf": [{"reference": f"RadiotherapyTreatmentPlan/{plan_id}"}],
    }

    treated_plan = RadiotherapyTreatedPlan(**treated_plan_data)
    result = asyncio.run(radiotherapy_treated_plan_store.save_radiotherapy_treated_plan(treated_plan_id, treated_plan))

    assert result.id == treated_plan_id
    assert result.partOf is not None
