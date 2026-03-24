"""ServiceRequest service layer for CRUD operations."""

import uuid
from rorepo.models.service_request_model import CustomServiceRequest
from rorepo.storage.service_request_store import (
    get_service_request_by_id,
    save_service_request,
    update_service_request,
    delete_service_request,
)
from rorepo.storage.tables import PatientTable
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


async def create_service_request_logic(service: CustomServiceRequest):
    """Create a new ServiceRequest."""
    # service = validator_service(resource)
    id_ = str(uuid.uuid4())
    service.id = id_
    ref = service.subject.reference
    patient_id = ref.split("/")[1]
    existing = await PatientTable.objects().get(PatientTable.id == patient_id)
    if not existing:
        raise_validation_error(
            [Issue("Referenced Patient does not exist", code="not-found", location=["subject"])], service
        )

    return await save_service_request(id_, service)


async def update_service_request_logic(id_: str, resource: CustomServiceRequest):
    """Update an existing ServiceRequest."""
    service = await update_service_request(id_, resource)
    return service


async def read_service_request_logic(id_: str):
    """Read a ServiceRequest by ID."""
    return await get_service_request_by_id(id_)


async def delete_service_request_logic(id_: str):
    """Delete a ServiceRequest by ID."""
    return await delete_service_request(id_)
