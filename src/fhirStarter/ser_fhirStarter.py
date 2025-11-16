"""FHIRStarter app for handling Patient and ServiceRequest resources using Piccolo ORM."""

import uvicorn
import uuid
from fhir.resources.patient import Patient
from fhir.resources.servicerequest import ServiceRequest

from fhirstarter import FHIRStarter, FHIRProvider, InteractionContext
from fhirstarter.exceptions import FHIRResourceNotFoundError

from smrt_project.tables import PatientTable, ServiceRequestTable

# Initialize the FastAPI-compatible FHIR app
app = FHIRStarter()

# Provider = décorateur qui relie mes handlers CRUD aux ressources FHIR
provider = FHIRProvider()


@app.get("/")
def root_app():
    """Root endpoint for health check."""
    return {"message": "Hello"}


# -------------------- PATIENT RESOURCE --------------------


@provider.read(Patient)
async def patient_read(context: InteractionContext, id_: str) -> Patient:
    """Retrieve a Patient resource from the database by ID."""
    row = await PatientTable.select().where(PatientTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError
    # Retourner la ressource validée FHIR
    return Patient.model_validate(row.data)


@provider.create(Patient)
async def patient_create(context: InteractionContext, resource: Patient) -> Patient:
    """Create a new Patient resource.

    Selon la spec FHIR, l'id envoyé par le client doit être ignoré.
    Je génère donc toujours un nouvel id côté serveur.
    """
    id_ = str(uuid.uuid4())

    # Vérifier qu'il n'y a pas déjà une ressource avec ce nouvel id (très improbable avec UUID)
    existing = await PatientTable.select().where(PatientTable.id == id_).first()
    if existing:
        # Cas rare, mais je protège quand même
        raise FHIRResourceNotFoundError

    # Sauvegarder la ressource avec l'id généré
    resource.id = id_
    await PatientTable(id=id_, data=resource.model_dump()).save()

    # Retourner la ressource complète avec son nouvel id
    return resource


@provider.update(Patient)
async def patient_update(context: InteractionContext, id_: str, resource: Patient) -> Patient:
    """Update an existing Patient resource by ID."""
    row = await PatientTable.select().where(PatientTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError

    await PatientTable.update({PatientTable.data: resource.model_dump()}).where(PatientTable.id == id_).run()
    resource.id = id_
    return resource


@provider.delete(Patient)
async def patient_delete(context: InteractionContext, id_: str) -> str:
    """Delete a Patient resource from the database by ID."""
    row = await PatientTable.select().where(PatientTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError

    await PatientTable.delete().where(PatientTable.id == id_).run()
    return id_


# -------------------- SERVICEREQUEST RESOURCE --------------------


@provider.read(ServiceRequest)
async def servicerequest_read(context: InteractionContext, id_: str) -> ServiceRequest:
    """Retrieve a ServiceRequest resource from the database by ID."""
    row = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError
    return ServiceRequest.model_validate_json(row.data)


@provider.create(ServiceRequest)
async def servicerequest_create(context: InteractionContext, resource: ServiceRequest) -> ServiceRequest:
    """Create a new ServiceRequest resource.

    Même logique que pour Patient : j’ignore l’id du client et j’en génère un nouveau.
    """
    id_ = str(uuid.uuid4())

    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if existing:
        raise FHIRResourceNotFoundError

    resource.id = id_
    await ServiceRequestTable(id=id_, data=resource.model_dump()).save()
    return resource


@provider.update(ServiceRequest)
async def servicerequest_update(context: InteractionContext, id_: str, resource: ServiceRequest) -> ServiceRequest:
    """Update an existing ServiceRequest resource by ID."""
    row = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError

    await (
        ServiceRequestTable.update({ServiceRequestTable.data: resource.model_dump()})
        .where(ServiceRequestTable.id == id_)
        .run()
    )
    resource.id = id_
    return resource


@provider.delete(ServiceRequest)
async def servicerequest_delete(context: InteractionContext, id_: str) -> str:
    """Delete a ServiceRequest resource from the database by ID."""
    row = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not row:
        raise FHIRResourceNotFoundError

    await ServiceRequestTable.delete().where(ServiceRequestTable.id == id_).run()
    return id_


# Register all resource handlers with the app
app.add_providers(provider)

if __name__ == "__main__":
    uvicorn.run("ser_fhirStarter:app", use_colors=True, reload=True)
