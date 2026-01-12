from fastapi.testclient import TestClient
from rorepo.api.patient import router
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from rorepo.helpers.fhir_utils import ValidationException

# Build a test app
app = FastAPI()


# Register the global exception handler
@app.exception_handler(ValidationException)
async def validation_exception_handler(request: Request, exc: ValidationException):
    return JSONResponse(status_code=exc.status_code, content=exc.to_operation_outcome())


app.include_router(router, prefix="/Patients")

client = TestClient(app)


# -----------------------------
# POST /patients
# -----------------------------
def test_create_patient_valid():
    payload = {
        "identifier": [{"value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    response = client.post("/Patients", json=payload)
    assert response.status_code == 200  # or 201 if you set it
    data = response.json()
    assert data["identifier"][0]["value"] == "123"


def test_create_patient_invalid():
    payload = {
        "name": [{"family": "Doe"}],  # missing given, identifier, birthDate, gender
    }

    response = client.post("/Patients", json=payload)
    assert response.status_code == 422 or response.status_code == 400

    data = response.json()
    assert data["resourceType"] == "OperationOutcome"


# -----------------------------
# GET /patients/{id}
# -----------------------------
def test_get_patient_not_found():
    response = client.get("/Patients/unknown-id")
    data = response.json()

    assert data["resourceType"] == "OperationOutcome"


# -----------------------------
# PUT /patients/{id}
# -----------------------------
def test_update_patient_invalid():
    payload = {
        "identifier": [{"value": "123"}],
        "name": [{"family": "Doe"}],  # missing given
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    response = client.put("/Patients/123", json=payload)
    data = response.json()

    assert data["resourceType"] == "OperationOutcome"


# -----------------------------
# DELETE /patients/{id}
# -----------------------------
def test_delete_patient_not_found():
    response = client.delete("/Patients/unknown-id")
    data = response.json()

    assert data["resourceType"] == "OperationOutcome"
