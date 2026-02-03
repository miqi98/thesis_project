"""RadiotherapyTreatedPlan storage operations for managing radiotherapy treated plan data in the database."""

import json

from rorepo.storage.tables import RadiotherapyTreatedPlanTable
from rorepo.models.RadiotherapyTreatedPlan_model import RadiotherapyTreatedPlan
from rorepo.helpers import fhir_utils


async def save_radiotherapy_treated_plan(id_: str, resource: RadiotherapyTreatedPlan):
    """Save a new radiotherapy treated plan to the database."""
    resource.id = id_
    performed = resource.performedPeriod
    start = getattr(performed, "start", None) if performed else None
    end = getattr(performed, "end", None) if performed else None
    subject_ref = getattr(resource.subject, "reference", None) if resource.subject else None
    part_of_ref = getattr(resource.partOf[0], "reference", None) if resource.partOf and resource.partOf[0] else None

    await RadiotherapyTreatedPlanTable(
        id=id_,
        status=resource.status,
        start=start,
        end=end,
        patient_ref=subject_ref,
        part_of_ref=part_of_ref,
        data=resource.model_dump_json(),
    ).save()
    return resource


async def update_radiotherapy_treated_plan(id_: str, resource: RadiotherapyTreatedPlan):
    """Update an existing radiotherapy treated plan in the database."""
    existing = await RadiotherapyTreatedPlanTable.select().where(RadiotherapyTreatedPlanTable.id == id_).first()
    if not existing:
        raise fhir_utils.ValidationException(
            [fhir_utils.Issue("RadiotherapyTreatedPlan not found", code="not-found")], status_code=404
        )

    resource.id = id_
    performed = resource.performedPeriod
    start = getattr(performed, "start", None) if performed else None
    end = getattr(performed, "end", None) if performed else None
    subject_ref = getattr(resource.subject, "reference", None) if resource.subject else None
    part_of_ref = getattr(resource.partOf[0], "reference", None) if resource.partOf and resource.partOf[0] else None

    await (
        RadiotherapyTreatedPlanTable.update(
            {
                RadiotherapyTreatedPlanTable.status: resource.status,
                RadiotherapyTreatedPlanTable.start: start,
                RadiotherapyTreatedPlanTable.end: end,
                RadiotherapyTreatedPlanTable.patient_ref: subject_ref,
                RadiotherapyTreatedPlanTable.part_of_ref: part_of_ref,
                RadiotherapyTreatedPlanTable.data: resource.model_dump_json(),
            }
        )
        .where(RadiotherapyTreatedPlanTable.id == id_)
        .run()
    )

    return resource


async def delete_radiotherapy_treated_plan(id_: str):
    """Delete a radiotherapy treated plan from the database."""
    existing = await RadiotherapyTreatedPlanTable.select().where(RadiotherapyTreatedPlanTable.id == id_).first()
    if not existing:
        raise fhir_utils.ValidationException(
            [fhir_utils.Issue("RadiotherapyTreatedPlan not found", code="not-found")], status_code=404
        )

    await RadiotherapyTreatedPlanTable.delete().where(RadiotherapyTreatedPlanTable.id == id_).run()
    return {"deleted": id_}


async def read_radiotherapy_treated_plan(id_: str):
    """Read a radiotherapy treated plan from the database by ID."""
    existing = await RadiotherapyTreatedPlanTable.objects().get(RadiotherapyTreatedPlanTable.id == id_)
    if not existing:
        raise fhir_utils.ValidationException(
            [fhir_utils.Issue(message="RadiotherapyTreatedPlan not found", code="not-found")], status_code=404
        )

    return json.loads(existing.data)  # convert string → dict
