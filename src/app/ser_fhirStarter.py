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
from smrt_project.tables import PatientTable
from smrt_project.tables import ServiceRequestTable

# Initialize the FastAPI-compatible FHIR app
app = FHIRStarter()

# Create a  FhirStarter decorator (a function) thet modifie the behavior of our resourses
# whithout change to it source code
provider = FHIRProvider()  # exclusively for interaction fhir resources on resources specification like patient


# Root endpoint for basic health check
@app.get("/")
def root_app():
    """Root endpoint for health check."""
    return {"message": "Hello"}


# -------------------- PATIENT RESOURCE --------------------


# Read a Patient resource by ID
# By defining handler that we will decorate using @provider.operation( resource)
# and this handler will treat the request or specific operation(CRUD)
# Since we will be interacting with  the database on the orm  and it can take time it is better to use
# async in the def of the function and await later so that other requests that don't need the orm or
# are more quick can be run while this one is running in the back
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
        raise FHIRUnprocessableEntityError(code="422", details_text="Patient resource must have an ID")

    # Check for duplicate ID
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if existing:
        raise FHIRUnprocessableEntityError(code="422", details_text="Patient with this ID already exists")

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


# Read a ServiceRequest resource by ID
@provider.read(ServiceRequest)
async def servicerequest_read(context: InteractionContext, id_: str) -> ServiceRequest:
    """Retrieve a ServiceRequest resource from the database by ID."""
    row = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError
    # Return the validated FHIR ServiceRequest model
    return ServiceRequest.model_validate_json(row.data)


# Create a new ServiceRequest resource
@provider.create(ServiceRequest)
async def servicerequest_create(context: InteractionContext, resource: ServiceRequest) -> str:
    """Create and store a new ServiceRequest resource in the database."""
    id_ = resource.id
    if not id_:
        raise FHIRUnprocessableEntityError(code="422", details_text="ServiceRequest must have an ID")

    # Check for duplicate ID
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if existing:
        raise FHIRUnprocessableEntityError(code="422", details_text="ServiceRequest with this ID already exists")

    # Save the new service request to the database
    await ServiceRequestTable(id=id_, data=resource.model_dump()).save()
    return id_


# Update an existing ServiceRequest resource
@provider.update(ServiceRequest)
async def servicerequest_update(context: InteractionContext, id_: str, resource: ServiceRequest) -> str:
    """Update an existing ServiceRequest resource in the database."""
    row = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError

    # Update the service request record
    await (
        ServiceRequestTable.update({ServiceRequestTable.data: resource.model_dump()})
        .where(ServiceRequestTable.id == id_)
        .run()
    )
    return id_


# Register all resource handlers with the app
app.add_providers(provider)  # this actually what create the endpoint

# Entry point to run the app with Uvicorn
if __name__ == "__main__":
    uvicorn.run("ser_fhirStarter:app", use_colors=True, reload=True)
