# src/rorepo/main.py
"""Main FastAPI application for the FHIR repository."""

from fastapi import FastAPI
from fastapi.responses import JSONResponse

# You MUST import your exception class
from src.rorepo.helpers.fhir_utils import ValidationException

# You MUST import your routers AFTER the exception class
from src.rorepo.api import (
    patient,
    service_request,
    appointment,
    cap_st,
)

app = FastAPI(title="SMRTup FHIR Simulation")


@app.exception_handler(ValidationException)
async def validation_exception_handler(request, exc: ValidationException):
    """Intercepet the error to return then in right way."""
    return JSONResponse(status_code=exc.status_code, content=exc.to_operation_outcome())


# Include routers
app.include_router(patient.router, prefix="/Patient", tags=["Patient"])
app.include_router(service_request.router, prefix="/ServiceRequest", tags=["ServiceRequest"])
app.include_router(appointment.router, prefix="/Appointment", tags=["FHIR"])
app.include_router(cap_st.router, tags=["Appointment"])
"""app.include_router(
    radiotherapy_course_prescription.router,
    prefix="/RadiotherapyCoursePrescription",
    tags=["RadiotherapyCoursePrescription"],
)"""
