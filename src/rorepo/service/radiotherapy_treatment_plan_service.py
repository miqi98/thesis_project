"""RadiotherapyTreatmentPlan service layer for CRUD operations."""

import uuid
from rorepo.models.radiotherapy_treatment_plan_model import RadiotherapyTreatmentPlan
from rorepo.storage.service_request_store import (
    get_service_request_by_id,
    save_service_request,
    update_service_request,
    delete_service_request,
    get_service_requests_by_identifier,
    check_service_request_exists,
)
from rorepo.storage.tables import PatientTable
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


async def create_radiotherapy_treatment_plan_logic(plan: RadiotherapyTreatmentPlan):
    """Create a new RadiotherapyTreatmentPlan."""
    id_ = str(uuid.uuid4())
    plan.id = id_
    ref = plan.subject.reference
    patient_id = ref.split("/")[1]
    existing = await PatientTable.objects().get(PatientTable.id == patient_id)
    if not existing:
        raise_validation_error(
            [Issue("Referenced Patient does not exist", code="not-found", location=["subject"])], plan
        )

    # Verify basedOn ServiceRequest exists
    if plan.basedOn:
        for based_on in plan.basedOn:
            based_on_ref = based_on.reference if not isinstance(based_on, dict) else based_on.get("reference")
            if based_on_ref and based_on_ref.startswith("ServiceRequest/"):
                sr_id = based_on_ref.split("/")[1]
                sr_exists = await check_service_request_exists(sr_id)
                if not sr_exists:
                    raise_validation_error(
                        [
                            Issue(
                                f"ServiceRequest '{sr_id}' not found in basedOn.",
                                code="not-found",
                                location=["basedOn"],
                            )
                        ],
                        plan,
                    )

    return await save_service_request(id_, plan)


async def update_radiotherapy_treatment_plan_logic(id_: str, resource: RadiotherapyTreatmentPlan):
    """Update an existing RadiotherapyTreatmentPlan."""
    # Verify basedOn ServiceRequest exists
    if resource.basedOn:
        for based_on in resource.basedOn:
            based_on_ref = based_on.reference if not isinstance(based_on, dict) else based_on.get("reference")
            if based_on_ref and based_on_ref.startswith("ServiceRequest/"):
                sr_id = based_on_ref.split("/")[1]
                sr_exists = await check_service_request_exists(sr_id)
                if not sr_exists:
                    raise_validation_error(
                        [
                            Issue(
                                f"ServiceRequest '{sr_id}' not found in basedOn.",
                                code="not-found",
                                location=["basedOn"],
                            )
                        ],
                        resource,
                    )

    plan = await update_service_request(id_, resource)
    return plan


async def read_radiotherapy_treatment_plan_logic(id_: str):
    """Read a RadiotherapyTreatmentPlan by ID."""
    return await get_service_request_by_id(id_)


async def delete_radiotherapy_treatment_plan_logic(id_: str):
    """Delete a RadiotherapyTreatmentPlan by ID."""
    return await delete_service_request(id_)


async def search_radiotherapy_treatment_plans_by_display_name(display_name: str):
    """Search RadiotherapyTreatmentPlans by displayName identifier."""
    return await get_service_requests_by_identifier("usual", display_name)


async def search_radiotherapy_treatment_plans_by_official_identifier(official: str):
    """Search RadiotherapyTreatmentPlans by official identifier."""
    return await get_service_requests_by_identifier("official", official)
