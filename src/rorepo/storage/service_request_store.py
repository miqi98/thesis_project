from src.rorepo.storage.tables import ServiceRequestTable

async def get_service_request_by_id(id_: str):
    return await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()

async def save_service_request(id_: str, resource):
    await ServiceRequestTable(id=id_, data=resource.model_dump_json()).save()

async def update_service_request(id_: str, resource):
    await ServiceRequestTable.update(
        {ServiceRequestTable.data: resource.model_dump_json()}
    ).where(ServiceRequestTable.id == id_).run()

async def delete_service_request(id_: str):
    await ServiceRequestTable.delete().where(ServiceRequestTable.id == id_).run()
