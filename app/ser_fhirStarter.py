"""FHIRStarter app for handling Patient and ServiceRequest resources using Piccolo ORM."""

# Import core server and FHIR resource models
import uvicorn
from fhir.resources.patient import Patient
from fhir.resources.servicerequest import ServiceRequest

# Import FHIRStarter framework components
from fhirstarter import FHIRStarter, FHIRProvider, InteractionContext
from fhirstarter.exceptions import FHIRResourceNotFoundError, FHIRUnprocessableEntityError

# Standard libraries

# Import Piccolo ORM tables for Patient and ServiceRequest
from smrt_project.patient_app.tables import PatientTable
from smrt_project.servicerequest_app.tables import ServiceRequestTable

# Initialize the FastAPI-compatible FHIR app
app = FHIRStarter()

# Create a FHIR provider to register resource interactions
provider = FHIRProvider()


# Root endpoint for basic health check
@app.get("/")
async def root_app():
    """Root endpoint for health check."""
    return {"message": "Hello"}


# -------------------- PATIENT RESOURCE --------------------


# Read a Patient resource by ID
@provider.read(Patient)
async def patient_read(context: InteractionContext, id_: str) -> Patient:
    """Retrieve a Patient resource from the database by ID."""
    row = await PatientTable.select().where(PatientTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError
    # Return the validated FHIR Patient model
    return Patient.model_validate_json(row.data)


# Create a new Patient resource
@provider.create(Patient)
async def patient_create(context: InteractionContext, resource: Patient) -> str:
    """Create and store a new Patient resource in the database."""
    id_ = resource.id
    if not id_:
        raise FHIRUnprocessableEntityError("Patient resource must have an ID")

    # Check for duplicate ID
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if existing:
        raise FHIRUnprocessableEntityError("Patient with this ID already exists")

    # Save the new patient to the database
    await PatientTable(id=id_, data=resource.model_dump()).save()
    return id_


# Update an existing Patient resource
@provider.update(Patient)
async def patient_update(context: InteractionContext, id_: str, resource: Patient) -> str:
    """Create and store a new ServiceRequest resource in the database."""
    row = await PatientTable.select().where(PatientTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError

    # Update the patient record
    await PatientTable.update({PatientTable.data: resource.model_dump()}).where(PatientTable.id == id_).run()
    return id_


# -------------------- SERVICEREQUEST RESOURCE --------------------


# Create a new ServiceRequest resource
@provider.create(ServiceRequest)
async def servicerequest(context: InteractionContext, resource: ServiceRequest) -> str:
    """Create and store a new ServiceRequest resource in the database."""
    id_ = resource.id
    if not id_:
        raise FHIRUnprocessableEntityError("ServiceRequest must have an ID")

    # Check for duplicate ID
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if existing:
        raise FHIRUnprocessableEntityError("ServiceRequest with this ID already exists")

    # Save the new service request to the database
    await ServiceRequestTable(id=id_, data=resource.model_dump()).save()
    return id_


# Register all resource handlers with the app
app.add_providers(provider)

# Entry point to run the app with Uvicorn
if __name__ == "__main__":
    uvicorn.run("ser_fhirStarter:app", use_colors=True, reload=True)
