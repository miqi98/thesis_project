"""ServiceRequest storage layer for database operations."""

from src.rorepo.storage.tables import ServiceRequestTable
from src.rorepo.models.service_request_model import CustomServiceRequest
from src.rorepo.helpers import fhir_utils
import json


async def get_service_request_by_id(id_: str):
    """Retrieve a ServiceRequest by ID from the database."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()

    if not existing:
        raise fhir_utils.ValidationException(
            [fhir_utils.Issue("ServiceRequest not found", code="not-found")], status_code=404
        )

    return json.loads(existing.data)


async def save_service_request(id_: str, resource: CustomServiceRequest):
    """Save a new ServiceRequest to the database."""
    patient_ref = None
    if resource.subject and resource.subject.reference:
        patient_ref = resource.subject.reference.replace("Patient/", "")

    # Extract code (FHIR R5: code.concept.coding[0].code)
    code_value = None
    if resource.code and getattr(resource.code, "concept", None):
        coding_list = getattr(resource.code.concept, "coding", None)
        if coding_list and len(coding_list) > 0:
            code_value = coding_list[0].code

    status_value = resource.status if resource.status else None

    await ServiceRequestTable(
        id=id_, code=code_value, status=status_value, patient_ref=patient_ref, data=resource.model_dump_json()
    ).save()

    # FHIR: POST must return 201 Created
    return resource, 201


async def update_service_request(id_: str, resource: CustomServiceRequest):
    """Update an existing ServiceRequest in the database."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()

    if not existing:
        raise fhir_utils.ValidationException(
            [fhir_utils.Issue("ServiceRequest not found", code="not-found")], status_code=404
        )

    patient_ref = None
    if resource.subject and resource.subject.reference:
        patient_ref = resource.subject.reference.replace("Patient/", "")

    await (
        ServiceRequestTable.update(
            {ServiceRequestTable.data: resource.model_dump_json(), ServiceRequestTable.patient_ref: patient_ref}
        )
        .where(ServiceRequestTable.id == id_)
        .run()
    )

    # FHIR: PUT returns 200 OK
    return resource, 200


async def delete_service_request(id_: str):
    """Delete a ServiceRequest from the database."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()

    if not existing:
        raise fhir_utils.ValidationException(
            [fhir_utils.Issue("ServiceRequest not found", code="not-found")], status_code=404
        )

    await ServiceRequestTable.delete().where(ServiceRequestTable.id == id_).run()

    # FHIR: DELETE must return 204 No Content (no body)
    return None, 204
