from fastapi.testclient import TestClient
from rorepo.api.appointment import router
from rorepo.api.patient import router as patient_router
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from rorepo.helpers.fhir_utils import ValidationException

# Build a test app
app = FastAPI()


# Register the global exception handler
@app.exception_handler(ValidationException)
async def validation_exception_handler(request: Request, exc: ValidationException):
    return JSONResponse(status_code=exc.status_code, content=exc.to_operation_outcome())


app.include_router(patient_router, prefix="/Patient")
app.include_router(router, prefix="/Appointment")

client = TestClient(app)


# -----------------------------
# POST /Appointment
# -----------------------------
def test_create_appointment_valid():
    """Test creating a valid appointment with an existing patient."""
    # First, create a patient
    patient_payload = {
        "identifier": [{"value": "test-patient-123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }
    patient_response = client.post("/Patient", json=patient_payload)
    assert patient_response.status_code == 200
    patient_data = patient_response.json()
    patient_id = patient_data["id"]

    # Now create an appointment with the patient reference
    payload = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": f"Patient/{patient_id}"}, "status": "accepted"}],
        "start": "2024-12-25T10:00:00Z",
        "end": "2024-12-25T11:00:00Z",
    }

    response = client.post("/Appointment", json=payload)
    assert response.status_code == 200 or response.status_code == 201
    data = response.json()
    assert data["status"] == "booked"
    assert data["participant"][0]["actor"]["reference"] == f"Patient/{patient_id}"


def test_create_appointment_missing_status():
    """Test creating appointment without status - should fail."""
    payload = {
        "resourceType": "Appointment",
        "participant": [{"actor": {"reference": "Patient/test-patient-123"}, "status": "accepted"}],
        "start": "2024-12-25T10:00:00Z",
        "end": "2024-12-25T11:00:00Z",
    }

    response = client.post("/Appointment", json=payload)
    assert response.status_code == 422 or response.status_code == 400
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


def test_create_appointment_invalid_status():
    """Test creating appointment with invalid status value."""
    payload = {
        "resourceType": "Appointment",
        "status": "invalid-status",
        "participant": [{"actor": {"reference": "Patient/test-patient-123"}, "status": "accepted"}],
        "start": "2024-12-25T10:00:00Z",
        "end": "2024-12-25T11:00:00Z",
    }

    response = client.post("/Appointment", json=payload)
    assert response.status_code == 422 or response.status_code == 400
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


def test_create_appointment_missing_participant():
    """Test creating appointment without participant - should fail."""
    payload = {
        "resourceType": "Appointment",
        "status": "booked",
        "start": "2024-12-25T10:00:00Z",
        "end": "2024-12-25T11:00:00Z",
    }

    response = client.post("/Appointment", json=payload)
    assert response.status_code == 422 or response.status_code == 400
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


def test_create_appointment_no_patient_participant():
    """Test creating appointment without Patient participant - should fail."""
    payload = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Practitioner/doc-123"}, "status": "accepted"}],
        "start": "2024-12-25T10:00:00Z",
        "end": "2024-12-25T11:00:00Z",
    }

    response = client.post("/Appointment", json=payload)
    assert response.status_code == 422 or response.status_code == 400
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


def test_create_appointment_missing_start():
    """Test creating appointment without start time - should fail."""
    payload = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Patient/test-patient-123"}, "status": "accepted"}],
        "end": "2024-12-25T11:00:00Z",
    }

    response = client.post("/Appointment", json=payload)
    assert response.status_code == 422 or response.status_code == 400
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


def test_create_appointment_missing_end():
    """Test creating appointment without end time - should fail."""
    payload = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Patient/test-patient-123"}, "status": "accepted"}],
        "start": "2024-12-25T10:00:00Z",
    }

    response = client.post("/Appointment", json=payload)
    assert response.status_code == 422 or response.status_code == 400
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


def test_create_appointment_end_before_start():
    """Test creating appointment where end time is before start time - should fail."""
    payload = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Patient/test-patient-123"}, "status": "accepted"}],
        "start": "2024-12-25T11:00:00Z",
        "end": "2024-12-25T10:00:00Z",
    }

    response = client.post("/Appointment", json=payload)
    assert response.status_code == 422 or response.status_code == 400
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


# -----------------------------
# GET /Appointment/{id}
# -----------------------------
def test_get_appointment_not_found():
    """Test retrieving a non-existent appointment."""
    response = client.get("/Appointment/unknown-id")
    assert response.status_code == 404
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


# -----------------------------
# PUT /Appointment/{id}
# -----------------------------
def test_update_appointment_invalid():
    """Test updating appointment with invalid data."""
    payload = {
        "resourceType": "Appointment",
        "status": "invalid-status",  # Invalid status
        "participant": [{"actor": {"reference": "Patient/test-patient-123"}, "status": "accepted"}],
        "start": "2024-12-25T10:00:00Z",
        "end": "2024-12-25T11:00:00Z",
    }

    response = client.put("/Appointment/test-id-123", json=payload)
    assert response.status_code == 422 or response.status_code == 400
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


def test_update_appointment_not_found():
    """Test updating a non-existent appointment."""
    payload = {
        "resourceType": "Appointment",
        "status": "booked",
        "participant": [{"actor": {"reference": "Patient/test-patient-123"}, "status": "accepted"}],
        "start": "2024-12-25T10:00:00Z",
        "end": "2024-12-25T11:00:00Z",
    }

    response = client.put("/Appointment/unknown-id", json=payload)
    assert response.status_code == 404
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


# -----------------------------
# DELETE /Appointment/{id}
# -----------------------------
def test_delete_appointment_not_found():
    """Test deleting a non-existent appointment."""
    response = client.delete("/Appointment/unknown-id")
    assert response.status_code == 404
    data = response.json()
    assert data["resourceType"] == "OperationOutcome"
