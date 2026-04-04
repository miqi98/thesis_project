"""ServiceRequest storage layer for database operations."""

from rorepo.storage.tables import ServiceRequestTable
from rorepo.models.service_request_model import CustomServiceRequest
from rorepo.helpers.fhir_utils import Issue, raise_validation_error
import json


async def check_service_request_exists(id_: str) -> bool:
    """Check if a ServiceRequest exists in the database by ID."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()
    return existing is not None


async def get_service_request_by_id(id_: str):
    """Retrieve a ServiceRequest by ID from the database."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()

    if not existing:
        raise_validation_error([Issue("ServiceRequest not found", code="not-found")], id_)

    # Piccolo select() returns dictionaries by default
    if isinstance(existing, dict):
        return json.loads(existing["data"])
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

    # Extract basedOn reference
    based_on_ref = None
    if resource.basedOn and len(resource.basedOn) > 0:
        ref = (
            resource.basedOn[0].get("reference")
            if isinstance(resource.basedOn[0], dict)
            else getattr(resource.basedOn[0], "reference", None)
        )
        if ref and ref.startswith("ServiceRequest/"):
            based_on_ref = ref.replace("ServiceRequest/", "")

    await ServiceRequestTable(
        id=id_,
        code=code_value,
        status=status_value,
        patient_ref=patient_ref,
        based_on_ref=based_on_ref,
        data=resource.model_dump_json(),
    ).save()

    # FHIR: POST must return 201 Created
    return resource


async def update_service_request(id_: str, resource: CustomServiceRequest):
    """Update an existing ServiceRequest in the database."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()

    if not existing:
        raise_validation_error([Issue("ServiceRequest not found", code="not-found")], id_)

    patient_ref = None
    if resource.subject and resource.subject.reference:
        patient_ref = resource.subject.reference.replace("Patient/", "")

    # Extract basedOn reference
    based_on_ref = None
    if resource.basedOn and len(resource.basedOn) > 0:
        ref = (
            resource.basedOn[0].get("reference")
            if isinstance(resource.basedOn[0], dict)
            else getattr(resource.basedOn[0], "reference", None)
        )
        if ref and ref.startswith("ServiceRequest/"):
            based_on_ref = ref.replace("ServiceRequest/", "")

    await (
        ServiceRequestTable.update(
            {
                ServiceRequestTable.data: resource.model_dump_json(),
                ServiceRequestTable.patient_ref: patient_ref,
                ServiceRequestTable.based_on_ref: based_on_ref,
            }
        )
        .where(ServiceRequestTable.id == id_)
        .run()
    )

    # FHIR: PUT returns 200 OK
    return resource


async def delete_service_request(id_: str):
    """Delete a ServiceRequest from the database."""
    existing = await ServiceRequestTable.select().where(ServiceRequestTable.id == id_).first()

    if not existing:
        raise_validation_error([Issue("ServiceRequest not found", code="not-found")], id_)

    await ServiceRequestTable.delete().where(ServiceRequestTable.id == id_).run()

    # FHIR: DELETE must return 204 No Content (no body)
    return None


async def get_service_requests_by_identifier(use_type: str, value: str):
    """Search for ServiceRequests by a specific identifier slice (e.g., 'usual' or 'official')."""
    all_existing = await ServiceRequestTable.select()
    results = []

    for existing in all_existing:
        data_dict = json.loads(existing["data"]) if isinstance(existing, dict) else json.loads(existing.data)

        identifiers = data_dict.get("identifier", [])
        for ident in identifiers:
            # Check if this identifier matches the requested use type and value
            if ident.get("use") == use_type and ident.get("value") == value:
                results.append(data_dict)
                break  # Found a match, no need to check other identifiers for this resource

    return results
