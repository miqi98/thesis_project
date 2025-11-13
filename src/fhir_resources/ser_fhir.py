"""FastAPI module using fhir.resources to simulate FHIR-compliant endpoints.

This module demonstrates CRUD operations for Patient and ServiceRequest resources,
persisted via Piccolo ORM.
"""

# -------------------- Imports --------------------
from fastapi import FastAPI
from fhir.resources.patient import Patient
from fhir.resources.servicerequest import ServiceRequest

# Import Piccolo ORM tables (custom project tables)
from fhir_resources_project.tables import PatientTable, ServiceRequestTable

# -------------------- App Initialization --------------------
app = FastAPI()


# -------------------- Root & Status Endpoints --------------------
@app.get("/")
def read_root():
    """Root endpoint: simple welcome message."""
    return {"message": "Hello"}


@app.get("/status")
def ping():
    """Service availability status endpoint."""
    return {"status": "OK"}


# -------------------- Patient Endpoints --------------------
@app.post("/Patient")
async def create_patient(resource: Patient):
    """Create a Patient resource using fhir.resources.

    - Validates that the resource has an ID.
    - Checks for duplicate IDs.
    - Saves the resource JSON into Piccolo ORM.
    """
    id_ = resource.id
    if not id_:
        return {"error": "Patient must have an ID"}

    # Check for existing patient
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if existing:
        return {"error": "Patient already exists"}

    # Save new patient
    patient_row = PatientTable(id=id_, data=resource.model_dump_json())
    await patient_row.save()
    return {"id": id_}


@app.put("/Patient/{id_}")
async def update_patient(id_: str, resource: Patient):
    """Update an existing Patient resource.

    - Validates that the patient exists.
    - Updates the stored JSON data.
    """
    # Check if patient exists
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        return {"error": "Patient not found"}

    # Update patient record
    await PatientTable.update({PatientTable.data: resource.model_dump_json()}).where(PatientTable.id == id_).run()
    return {"id": id_}


@app.get("/Patient/{id_}")
async def read_patient(id_: str):
    """Read an existing Patient resource.

    - Fetches the patient by ID.
    - Returns the validated FHIR Patient model.
    """
    # Check if patient exists
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if not existing:
        return {"error": "Patient not found"}

    # If data is stored as JSON string, validate back into FHIR Patient
    payload = existing["data"]
    # If stored as JSON string
    if isinstance(payload, str):
        return Patient.model_validate_json(payload)

    # If stored as dict
    return Patient.model_validate(payload)


# -------------------- ServiceRequest Endpoints --------------------
@app.post("/ServiceRequest")
async def create_servicerequest(resource: ServiceRequest):
    """Create a ServiceRequest resource using fhir.resources.

    - Validates that the resource has an ID.
    - Checks for duplicate IDs.
    - Saves the resource JSON into Piccolo ORM.
    """
    id_ = resource.id
    if not id_:
        return {"error": "each resource must have an ID"}

    # Check for existing service
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if existing:
        return {"error": "Service already exists"}

    # Save new service
    service_row = ServiceRequestTable(id=id_, data=resource.model_dump_json())
    await service_row.save()
    return {"id": id_}


@app.put("/ServiceRequest/{id_}")
async def update_service(id_: str, resource: ServiceRequest):
    """Update an existing ServiceRequest resource.

    - Validates that the service exists.
    - Updates the stored JSON data.
    """
    # Check if service exists
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not existing:
        return {"error": "service not found"}

    # Update service record
    await (
        ServiceRequestTable.update({ServiceRequestTable.data: resource.model_dump_json()})
        .where(ServiceRequestTable.id == id_)
        .run()
    )
    return {"id": id_}


@app.get("/ServiceRequest/{id_}")
async def read_ServiceRequest(id_: str):
    """Read an existing ServiceRequest resource.

    - Fetches the service request by ID.
    - Returns the validated FHIR ServiceRequest model.
    """
    # Check if service exists
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not existing:
        return {"error": "service not found"}

    payload = existing["data"]
    # If stored as JSON string
    if isinstance(payload, str):
        return ServiceRequest.model_validate_json(payload)

    # If stored as dict
    return ServiceRequest.model_validate(payload)
