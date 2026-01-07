"""API endpoints for ServiceRequest."""

from fastapi import APIRouter
from src.rorepo.service import service_request_service
from src.rorepo.models.service_request_model import CustomServiceRequest

router = APIRouter()


@router.post("")
async def create_service_request(resource: CustomServiceRequest):
    """Create a new ServiceRequest."""
    return await service_request_service.create_service_request_logic(resource)


@router.put("/{id_}")
async def update_service_request(id_: str, resource: CustomServiceRequest):
    """Update an existing ServiceRequest."""
    return await service_request_service.update_service_request_logic(id_, resource)


@router.get("/{id_}")
async def read_service_request(id_: str):
    """Read a ServiceRequest by ID."""
    return await service_request_service.read_service_request_logic(id_)


@router.delete("/{id_}")
async def delete_service_request(id_: str):
    """Delete a ServiceRequest by ID."""
    return await service_request_service.delete_service_request_logic(id_)
