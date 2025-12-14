"""ServiceRequest storage layer for database operations."""

from src.rorepo.storage.tables import ServiceRequestTable


async def get_service_request_by_id(id_: str):
    """Retrieve a ServiceRequest by ID from the database."""
    return await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()


async def save_service_request(id_: str, resource):
    """Save a ServiceRequest to the database."""
    await ServiceRequestTable(id=id_, data=resource.model_dump_json()).save()


async def update_service_request(id_: str, resource):
    """Update a ServiceRequest in the database."""
    await (
        ServiceRequestTable.update({ServiceRequestTable.data: resource.model_dump_json()})
        .where(ServiceRequestTable.id == id_)
        .run()
    )


async def delete_service_request(id_: str):
    """Delete a ServiceRequest from the database."""
    await ServiceRequestTable.delete().where(ServiceRequestTable.id == id_).run()
