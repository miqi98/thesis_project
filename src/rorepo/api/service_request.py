from fastapi import APIRouter
from fhir.resources.servicerequest import ServiceRequest
from src.rorepo.service.service_request_service import (
    create_service_request_logic,
    update_service_request_logic,
    read_service_request_logic,
    delete_service_request_logic
)

router = APIRouter()

@router.post("/")
async def create_service_request(resource: ServiceRequest):
    return await create_service_request_logic(resource)

@router.put("/{id_}")
async def update_service_request(id_: str, resource: ServiceRequest):
    return await update_service_request_logic(id_, resource)

@router.get("/{id_}")
async def read_service_request(id_: str):
    return await read_service_request_logic(id_)

@router.delete("/{id_}")
async def delete_service_request(id_: str):
    return await delete_service_request_logic(id_)
