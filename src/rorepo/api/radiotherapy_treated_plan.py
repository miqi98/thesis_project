"""RadiotherapyTreatedPlan API endpoints for managing FHIR RadiotherapyTreatedPlan resources."""

from fastapi import APIRouter

from rorepo.models.RadiotherapyTreatedPlan_model import RadiotherapyTreatedPlan
from rorepo.service import radiotherapy_treated_plan_service


router = APIRouter()


@router.post("")
async def create_radiotherapy_treated_plan_route(resource: RadiotherapyTreatedPlan):
    """Create a new radiotherapy treated plan."""
    result = await radiotherapy_treated_plan_service.create_radiotherapy_treated_plan(resource)
    return result.model_dump()


@router.put("/{id_}")
async def update_radiotherapy_treated_plan_route(id_: str, resource: RadiotherapyTreatedPlan):
    """Update an existing radiotherapy treated plan resource."""
    result = await radiotherapy_treated_plan_service.update_radiotherapy_treated_plan(id_, resource)
    return result.model_dump()


@router.delete("/{id_}")
async def delete_radiotherapy_treated_plan_route(id_: str):
    """Delete a radiotherapy treated plan resource by ID."""
    return await radiotherapy_treated_plan_service.delete_radiotherapy_treated_plan(id_)


@router.get("/{id_}")
async def get_radiotherapy_treated_plan(id_: str):
    """Retrieve a radiotherapy treated plan resource by ID."""
    plan_dict = await radiotherapy_treated_plan_service.read_radiotherapy_treated_plan(id_)
    # If it's an OperationOutcome, return as-is
    if plan_dict.get("resourceType") == "OperationOutcome":
        return plan_dict
    # Otherwise, cast to RadiotherapyTreatedPlan
    plan = RadiotherapyTreatedPlan(**plan_dict)
    return plan.model_dump()
