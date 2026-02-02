"""API endpoints for Radiotherapy Course Prescription."""

from fastapi import APIRouter
from rorepo.intressants.radiotherapy_course_prescription_model import RadiotherapyCoursePrescription
from rorepo.intressants.radiotherapy_course_prescription_service import (
    create_course_prescription_logic,
    update_course_prescription_logic,
    read_course_prescription_logic,
    delete_course_prescription_logic,
)

router = APIRouter()


@router.post("")
async def create_course_prescription(resource: RadiotherapyCoursePrescription):
    """Create a new Radiotherapy Course Prescription."""
    return await create_course_prescription_logic(resource)


@router.put("{id_}")
async def update_course_prescription(id_: str, resource: RadiotherapyCoursePrescription):
    """Update an existing Radiotherapy Course Prescription."""
    return await update_course_prescription_logic(id_, resource)


@router.get("{id_}")
async def read_course_prescription(id_: str):
    """Read a Radiotherapy Course Prescription by ID."""
    return await read_course_prescription_logic(id_)


@router.delete("{id_}")
async def delete_course_prescription(id_: str):
    """Delete a Radiotherapy Course Prescription by ID."""
    return await delete_course_prescription_logic(id_)
