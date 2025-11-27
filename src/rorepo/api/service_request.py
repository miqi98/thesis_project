"""ServiceRequest API endpoints for managing FHIR ServiceRequest resources."""

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from fhir.resources.servicerequest import ServiceRequest
import uuid

from src.rorepo.storage.tables import ServiceRequestTable
from src.rorepo.helpers.fhir_utils import operation_outcome

router = APIRouter()

@router.post("/")
async def create_service_request(resource: ServiceRequest):
    """Create a new ServiceRequest resource."""
    id_ = str(uuid.uuid4())
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if existing:
        return JSONResponse(status_code=409, content=operation_outcome("ServiceRequest already exists", "duplicate"))

    resource.id = id_
    await ServiceRequestTable(id=id_, data=resource.model_dump_json()).save()
    return resource

@router.put("/{id_}")
async def update_service_request(id_: str, resource: ServiceRequest):
    """Update an existing ServiceRequest resource."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("ServiceRequest not found", "not-found"))

    await ServiceRequestTable.update(
        {ServiceRequestTable.data: resource.model_dump_json()}
    ).where(ServiceRequestTable.id == id_).run()
    resource.id = id_
    return resource

@router.get("/{id_}")
async def read_service_request(id_: str):
    """Retrieve a ServiceRequest resource by ID."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("ServiceRequest not found", "not-found"))

    payload = existing.data
    if isinstance(payload, str):
        return ServiceRequest.model_validate_json(payload)
    return ServiceRequest.model_validate(payload)

@router.delete("/{id_}")
async def delete_service_request(id_: str):
    """Delete a ServiceRequest resource by ID."""
    row = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    if not row:
        return JSONResponse(status_code=404, content=operation_outcome("ServiceRequest not found", "not-found"))

    await ServiceRequestTable.delete().where(ServiceRequestTable.id == id_).run()
    return {"deleted": id_}
