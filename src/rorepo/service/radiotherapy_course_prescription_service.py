"""Radiotherapy Course Prescription service layer for CRUD operations."""

import uuid
from fastapi.responses import JSONResponse
from src.rorepo.models.radiotherapy_course_prescription_model import RadiotherapyCoursePrescription
from src.rorepo.storage.service_request_store import (
    get_service_request_by_id,
    save_service_request,
    update_service_request,
    delete_service_request
)
from src.rorepo.helpers.fhir_utils import operation_outcome


async def create_course_prescription_logic(resource: RadiotherapyCoursePrescription):
    """Create a new Radiotherapy Course Prescription."""
    id_ = str(uuid.uuid4())
    existing = await get_service_request_by_id(id_)
    if existing:
        return JSONResponse(
            status_code=409,
            content=operation_outcome("RadiotherapyCoursePrescription already exists", "duplicate")
        )

    # Run CodeX constraints via model validation
    try:
        validated = RadiotherapyCoursePrescription.model_validate(resource.dict())
    except Exception as e:
        return JSONResponse(status_code=400, content=operation_outcome(str(e), "invalid"))

    validated.id = id_
    await save_service_request(id_, validated)
    return validated


async def update_course_prescription_logic(id_: str, resource: RadiotherapyCoursePrescription):
    """Update an existing Radiotherapy Course Prescription."""
    existing = await get_service_request_by_id(id_)
    if not existing:
        return JSONResponse(
            status_code=404,
            content=operation_outcome("RadiotherapyCoursePrescription not found", "not-found")
        )

    try:
        validated = RadiotherapyCoursePrescription.model_validate(resource.dict())
    except Exception as e:
        return JSONResponse(status_code=400, content=operation_outcome(str(e), "invalid"))

    validated.id = id_
    await update_service_request(id_, validated)
    return validated


async def read_course_prescription_logic(id_: str):
    """Read a Radiotherapy Course Prescription by ID."""
    existing = await get_service_request_by_id(id_)
    if not existing:
        return JSONResponse(
            status_code=404,
            content=operation_outcome("RadiotherapyCoursePrescription not found", "not-found")
        )

    payload = existing.data
    return (
        RadiotherapyCoursePrescription.model_validate_json(payload)
        if isinstance(payload, str)
        else RadiotherapyCoursePrescription.model_validate(payload)
    )


async def delete_course_prescription_logic(id_: str):
    """Delete a Radiotherapy Course Prescription by ID."""
    row = await get_service_request_by_id(id_)
    if not row:
        return JSONResponse(
            status_code=404,
            content=operation_outcome("RadiotherapyCoursePrescription not found", "not-found")
        )

    await delete_service_request(id_)
    return {"deleted": id_}
