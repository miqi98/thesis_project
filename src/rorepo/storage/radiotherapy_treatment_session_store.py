"""RadiotherapyTreatmentSession storage operations for managing radiotherapy treatment session data in the database."""

import json

from rorepo.storage.tables import RadiotherapyTreatmentSessionTable
from rorepo.models.RadiotherapyTreatmentSession_model import RadiotherapyTreatmentSession
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


async def save_radiotherapy_treatment_session(id_: str, resource: RadiotherapyTreatmentSession):
    """Save a new radiotherapy treatment session to the database."""
    resource.id = id_
    period = getattr(resource, "actualPeriod", None) or getattr(resource, "period", None)
    start = getattr(period, "start", None) if period else None
    end = getattr(period, "end", None) if period else None
    subject_ref = getattr(resource.subject, "reference", None) if resource.subject else None
    location_ref = (
        getattr(resource.location[0].location, "reference", None)
        if resource.location and resource.location[0]
        else None
    )

    await RadiotherapyTreatmentSessionTable(
        id=id_,
        status=resource.status,
        start=start,
        end=end,
        patient_ref=subject_ref,
        location_ref=location_ref,
        data=resource.model_dump_json(),
    ).save()
    return resource


async def update_radiotherapy_treatment_session(id_: str, resource: RadiotherapyTreatmentSession):
    """Update an existing radiotherapy treatment session in the database."""
    existing = (
        await RadiotherapyTreatmentSessionTable.select().where(RadiotherapyTreatmentSessionTable.id == id_).first()
    )
    if not existing:
        raise_validation_error([Issue("RadiotherapyTreatmentSession not found", code="not-found")], id_)

    resource.id = id_
    period = getattr(resource, "actualPeriod", None) or getattr(resource, "period", None)
    start = getattr(period, "start", None) if period else None
    end = getattr(period, "end", None) if period else None
    subject_ref = getattr(resource.subject, "reference", None) if resource.subject else None
    location_ref = (
        getattr(resource.location[0].location, "reference", None)
        if resource.location and resource.location[0]
        else None
    )

    await (
        RadiotherapyTreatmentSessionTable.update(
            {
                RadiotherapyTreatmentSessionTable.status: resource.status,
                RadiotherapyTreatmentSessionTable.start: start,
                RadiotherapyTreatmentSessionTable.end: end,
                RadiotherapyTreatmentSessionTable.patient_ref: subject_ref,
                RadiotherapyTreatmentSessionTable.location_ref: location_ref,
                RadiotherapyTreatmentSessionTable.data: resource.model_dump_json(),
            }
        )
        .where(RadiotherapyTreatmentSessionTable.id == id_)
        .run()
    )

    return resource


async def delete_radiotherapy_treatment_session(id_: str):
    """Delete a radiotherapy treatment session from the database."""
    existing = (
        await RadiotherapyTreatmentSessionTable.select().where(RadiotherapyTreatmentSessionTable.id == id_).first()
    )
    if not existing:
        raise_validation_error([Issue("RadiotherapyTreatmentSession not found", code="not-found")], id_)

    await RadiotherapyTreatmentSessionTable.delete().where(RadiotherapyTreatmentSessionTable.id == id_).run()
    return {"deleted": id_}


async def read_radiotherapy_treatment_session(id_: str):
    """Read a radiotherapy treatment session from the database by ID."""
    existing = await RadiotherapyTreatmentSessionTable.objects().get(RadiotherapyTreatmentSessionTable.id == id_)
    if not existing:
        raise_validation_error([Issue(message="RadiotherapyTreatmentSession not found", code="not-found")], id_)

    return json.loads(existing.data)  # convert string → dict
