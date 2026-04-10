"""RadiotherapyTreatedPlan service layer for CRUD operations."""

import uuid
from rorepo.models.RadiotherapyTreatedPlan_model import RadiotherapyTreatedPlan

from rorepo.storage import radiotherapy_treated_plan_store


async def create_radiotherapy_treated_plan(resource: RadiotherapyTreatedPlan):
    """Create a new RadiotherapyTreatedPlan."""
    id_ = str(uuid.uuid4())
    return await radiotherapy_treated_plan_store.save_radiotherapy_treated_plan(id_, resource)


async def update_radiotherapy_treated_plan(id_: str, resource: RadiotherapyTreatedPlan):
    """Update an existing RadiotherapyTreatedPlan."""
    plan = await radiotherapy_treated_plan_store.update_radiotherapy_treated_plan(id_, resource)
    return plan


async def delete_radiotherapy_treated_plan(id_: str):
    """Delete a RadiotherapyTreatedPlan by ID."""
    return await radiotherapy_treated_plan_store.delete_radiotherapy_treated_plan(id_)


async def read_radiotherapy_treated_plan(id_: str):
    """Read a RadiotherapyTreatedPlan by ID."""
    plan = await radiotherapy_treated_plan_store.read_radiotherapy_treated_plan(id_)
    return plan
