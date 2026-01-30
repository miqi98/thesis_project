from fastapi.testclient import TestClient
from rorepo.api.cap_st import router
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from rorepo.helpers.fhir_utils import ValidationException

# Build a test app
app = FastAPI()


# Register the global exception handler
@app.exception_handler(ValidationException)
async def validation_exception_handler(request: Request, exc: ValidationException):
    return JSONResponse(status_code=exc.status_code, content=exc.to_operation_outcome())


app.include_router(router)

client = TestClient(app)


# -----------------------------
# GET /metadata
# -----------------------------
def test_get_capability_statement():
    """Test retrieving the capability statement."""
    response = client.get("/metadata")

    # Should return 200 OK
    assert response.status_code == 200

    # Parse the response
    data = response.json()

    # Verify it's a CapabilityStatement resource
    assert data["resourceType"] == "CapabilityStatement"

    # Verify required fields
    assert data["status"] == "active"
    assert "date" in data
    assert data["kind"] == "instance"
    assert data["fhirVersion"] == "5"
    assert "json" in data["format"]

    # Verify REST configuration
    assert "rest" in data
    assert len(data["rest"]) > 0
    assert data["rest"][0]["mode"] == "server"

    # Verify Patient resource is listed
    resources = data["rest"][0]["resource"]
    patient_resource = next((r for r in resources if r["type"] == "Patient"), None)
    assert patient_resource is not None

    # Verify Patient interactions
    interactions = [i["code"] for i in patient_resource["interaction"]]
    assert "read" in interactions
    assert "search-type" in interactions
    assert "create" in interactions


def test_capability_statement_structure():
    """Test that the capability statement has the correct structure."""
    response = client.get("/metadata")
    assert response.status_code == 200

    data = response.json()

    # Check for essential FHIR CapabilityStatement fields
    required_fields = ["resourceType", "status", "date", "kind", "fhirVersion", "format", "rest"]
    for field in required_fields:
        assert field in data, f"Missing required field: {field}"


def test_capability_statement_json_format():
    """Test that the capability statement supports JSON format."""
    response = client.get("/metadata")
    assert response.status_code == 200

    data = response.json()
    assert "format" in data
    assert "json" in data["format"]


def test_capability_statement_server_mode():
    """Test that the capability statement is configured as a server."""
    response = client.get("/metadata")
    assert response.status_code == 200

    data = response.json()
    assert "rest" in data
    assert len(data["rest"]) > 0

    # Should have at least one REST configuration in server mode
    server_configs = [r for r in data["rest"] if r["mode"] == "server"]
    assert len(server_configs) > 0


def test_capability_statement_patient_resource():
    """Test that Patient resource is properly configured in capability statement."""
    response = client.get("/metadata")
    assert response.status_code == 200

    data = response.json()
    resources = data["rest"][0]["resource"]

    # Find Patient resource
    patient_resource = next((r for r in resources if r["type"] == "Patient"), None)
    assert patient_resource is not None, "Patient resource not found in capability statement"

    # Verify it has interactions defined
    assert "interaction" in patient_resource
    assert len(patient_resource["interaction"]) > 0
