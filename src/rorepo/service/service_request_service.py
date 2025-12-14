"""ServiceRequest service layer for CRUD operations."""

import uuid
from fastapi.responses import JSONResponse
from fhir.resources.servicerequest import ServiceRequest
from src.rorepo.storage.service_request_store import (
    get_service_request_by_id,
    save_service_request,
    update_service_request,
    delete_service_request,
)
from src.rorepo.helpers.fhir_utils import operation_outcome


async def create_service_request_logic(resource: ServiceRequest):
    """Create a new ServiceRequest."""
    id_ = str(uuid.uuid4())
    existing = await get_service_request_by_id(id_)
    if existing:
        return JSONResponse(status_code=409, content=operation_outcome("ServiceRequest already exists", "duplicate"))

    resource.id = id_
    await save_service_request(id_, resource)
    return resource


async def update_service_request_logic(id_: str, resource: ServiceRequest):
    """Update an existing ServiceRequest."""
    existing = await get_service_request_by_id(id_)
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("ServiceRequest not found", "not-found"))

    await update_service_request(id_, resource)
    resource.id = id_
    return resource


async def read_service_request_logic(id_: str):
    """Read a ServiceRequest by ID."""
    existing = await get_service_request_by_id(id_)
    if not existing:
        return JSONResponse(status_code=404, content=operation_outcome("ServiceRequest not found", "not-found"))

    payload = existing.data
    return (
        ServiceRequest.model_validate_json(payload)
        if isinstance(payload, str)
        else ServiceRequest.model_validate(payload)
    )


async def delete_service_request_logic(id_: str):
    """Delete a ServiceRequest by ID."""
    row = await get_service_request_by_id(id_)
    if not row:
        return JSONResponse(status_code=404, content=operation_outcome("ServiceRequest not found", "not-found"))

    await delete_service_request(id_)
    return {"deleted": id_}
