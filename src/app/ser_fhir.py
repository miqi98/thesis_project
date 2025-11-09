"""FastAPI module using fhir.resources to simulate FHIR-compliant endpoints."""

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fhir.resources.patient import Patient
from fhir.resources.servicerequest import ServiceRequest

app = FastAPI()


@app.get("/")
def read_root():
    """Return a welcome message for the root endpoint."""
    return {"message": "Hello"}


@app.get("/ping")
def ping():
    """Return service availability status."""
    return {"status": "OK"}


@app.post("/Patient")
async def create_patient(request: Request):
    """Create a Patient resource using fhir.resources."""
    data = await request.json()
    patient = Patient.parse_obj(jsonable_encoder(data))
    return patient.dict()


@app.post("/ServiceRequest")
async def create_service_request(request: Request):
    """Create a ServiceRequest resource using fhir.resources."""
    data = await request.json()
    sr = ServiceRequest.parse_obj(jsonable_encoder(data))
    return sr.dict()


@app.post("/ServiceRequest/with-extension")
async def create_service_request_with_extension(request: Request):
    """Create a ServiceRequest with extensions using fhir.resources."""
    data = await request.json()
    sr = ServiceRequest.parse_obj(jsonable_encoder(data))
    return sr.dict()
