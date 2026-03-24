"""RadiotherapyTreatmentPlan service layer for CRUD operations."""

import uuid
from rorepo.models.radiotherapy_treatment_plan_model import RadiotherapyTreatmentPlan
from rorepo.storage.service_request_store import (
    get_service_request_by_id,
    save_service_request,
    update_service_request,
    delete_service_request,
    get_service_requests_by_identifier,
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

    return await save_service_request(id_, plan)


async def update_radiotherapy_treatment_plan_logic(id_: str, resource: RadiotherapyTreatmentPlan):
    """Update an existing RadiotherapyTreatmentPlan."""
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
