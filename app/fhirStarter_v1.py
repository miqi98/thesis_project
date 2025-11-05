"""FHIRStarter v1 — dict-based implementation for Patient and ServiceRequest resources."""

# Import necessary modules for running the FastAPI app and handling FHIR resources
import uvicorn  # ASGI server to run the app
import fhirstarter  # Main FHIRStarter framework
from fhir.resources.patient import Patient  # FHIR Patient resource model
from fhir.resources.servicerequest import ServiceRequest  # FHIR ServiceRequest resource model
from fhirstarter import FHIRStarter, FHIRProvider, InteractionContext  # Core FHIRStarter components
from fhirstarter.exceptions import FHIRResourceNotFoundError, FHIRUnprocessableEntityError  # Custom FHIR exceptions
from pathlib import Path  # Used to locate the fhirstarter directory
from typing import Dict  # For type hinting the in-memory database

"""
FHIRStarter v1 — dict-based implementation for Patient and ServiceRequest resources.
This version uses a simple Python dictionary as the data store instead of a real database.
"""

# Initialize the FHIRStarter app
app = FHIRStarter()

# In-memory "database" to store resources by type and ID
DATABASE: Dict[str, Dict[str, str]] = {
    "Patient": {},  # Stores Patient resources
    "Practitioner": {},  # Placeholder for Practitioner resources (not yet implemented)
}

# Create a provider to register FHIR resource handlers
provider = FHIRProvider()


@app.get("/")
async def root_app():
    """Root endpoint for health check."""
    return {"message": "Hello"}  # Simple response to confirm the app is running


@provider.read(Patient)
async def patient_read(context: InteractionContext, id_: str) -> Patient:
    """Retrieve a Patient resource by ID."""
    patient = DATABASE["Patient"].get(id_)  # Look up the patient in the in-memory DB
    if not patient:
        raise FHIRResourceNotFoundError  # Raise error if not found
    return Patient.model_validate_json(patient)  # Convert JSON string back to Patient object


@provider.create(Patient)
async def patient_create(context: InteractionContext, resource: Patient) -> str:
    """Create a new Patient resource."""
    id_ = resource.id  # Extract ID from the incoming Patient resource
    if not id_:
        raise FHIRUnprocessableEntityError("Patient resource must have an ID")  # ID is required
    if id_ in DATABASE["Patient"]:
        raise FHIRUnprocessableEntityError("Patient with this ID already exists")  # Prevent duplicates
    DATABASE["Patient"][id_] = resource.model_dump_json()  # Store serialized Patient in DB
    return id_  # Return the ID as confirmation


@provider.update(Patient)
async def patient_update(context: InteractionContext, id_: str, resource: Patient) -> str:
    """Update an existing Patient resource."""
    if id_ not in DATABASE["Patient"]:
        raise FHIRResourceNotFoundError  # Can't update if it doesn't exist
    DATABASE["Patient"][id_] = resource.model_dump_json()  # Overwrite with new data
    return id_  # Return the ID as confirmation


@provider.create(ServiceRequest)
async def servicerequest(context: InteractionContext, resource: ServiceRequest) -> str:
    """Create a new ServiceRequest resource."""
    try:
        id_ = resource.id  # Extract ID from the ServiceRequest
        if not id_:
            raise FHIRUnprocessableEntityError("ServiceRequest must have an ID")  # ID is required
        if "ServiceRequest" not in DATABASE:
            DATABASE["ServiceRequest"] = {}  # Initialize if not present
        DATABASE["ServiceRequest"][id_] = resource.model_dump_json()  # Store serialized ServiceRequest
        return id_  # Return the ID as confirmation
    except Exception as e:
        print(f"Error in servicerequest: {e}")  # Log unexpected errors
        raise  # Re-raise the exception for FastAPI to handle


# Register all resource handlers with the app
app.add_providers(provider)


# Run the app using uvicorn if this file is executed directly
if __name__ == "__main__":
    fhirstarter_dir = Path(fhirstarter.__file__).parent  # Locate the fhirstarter module directory
    uvicorn.run("ser_fhirStarter:app", use_colors=True, reload=True)  # Start the server with auto-reload
