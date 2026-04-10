"""Main FastAPI application for the FHIR repository."""

import os

# Set Piccolo configuration path so the DB engine can be found
os.environ["PICCOLO_CONF"] = "rorepo.storage.piccolo_conf"

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from rorepo.api import (
    patient,
    service_request,
    appointment,
    cap_st,
    radiotherapy_treatment_session,
    radiotherapy_treated_plan,
)

app = FastAPI(title="SMRTup FHIR Simulation")


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic request validation errors."""
    issues = []
    for error in exc.errors():
        location = ".".join(str(loc) for loc in error.get("loc", []) if loc != "body")
        issues.append(
            {
                "message": error.get("msg", "Validation error"),
                "code": error.get("type", "invalid"),
                "location": [location] if location else [],
            }
        )

    operation_outcome = {
        "resourceType": "OperationOutcome",
        "issue": [
            {
                "severity": "error",
                "code": issue["code"],
                "details": {"text": issue["message"]},
                "location": issue["location"],
            }
            for issue in issues
        ],
    }
    return JSONResponse(status_code=422, content=operation_outcome)


@app.exception_handler(ValidationError)
async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
    """Handle Pydantic model validation errors."""
    issues = []
    for error in exc.errors():
        location = ".".join(str(loc) for loc in error.get("loc", []) if loc not in ("__root__",))
        issues.append(
            {
                "message": error.get("msg", "Validation error"),
                "code": error.get("type", "invalid"),
                "location": [location] if location else [],
            }
        )

    operation_outcome = {
        "resourceType": "OperationOutcome",
        "issue": [
            {
                "severity": "error",
                "code": issue["code"],
                "details": {"text": issue["message"]},
                "location": issue["location"],
            }
            for issue in issues
        ],
    }
    return JSONResponse(status_code=422, content=operation_outcome)


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle any unexpected exceptions and return a proper error response."""
    import traceback

    # Log the exception for debugging
    print(f"Unexpected error: {exc}")
    print(traceback.format_exc())

    operation_outcome = {
        "resourceType": "OperationOutcome",
        "issue": [
            {
                "severity": "error",
                "code": "exception",
                "details": {"text": str(exc) or "An unexpected error occurred"},
                "location": [],
            }
        ],
    }
    return JSONResponse(status_code=500, content=operation_outcome)


# Include routers
app.include_router(patient.router, prefix="/Patient", tags=["Patient"])
app.include_router(service_request.router, prefix="/ServiceRequest", tags=["ServiceRequest"])

# NOTE: RadiotherapyTreatmentPlan inherits from ServiceRequest. It reuses the ServiceRequest
# API router, and storage layer. Even though a separate database table
# (RadiotherapyTreatmentPlanTable) is defined, the operations currently route through ServiceRequest.
app.include_router(service_request.router, prefix="/RadiotherapyTreatmentPlan", tags=["RadiotherapyTreatmentPlan"])
app.include_router(
    radiotherapy_treated_plan.router, prefix="/RadiotherapyTreatedPlan", tags=["RadiotherapyTreatedPlan"]
)
app.include_router(appointment.router, prefix="/Appointment", tags=["Appointment"])
app.include_router(
    radiotherapy_treatment_session.router, prefix="/RadiotherapyTreatmentSession", tags=["RadiotherapyTreatmentSession"]
)
app.include_router(cap_st.router, tags=["FHIR"])
"""app.include_router(
    radiotherapy_course_prescription.router,
    prefix="/RadiotherapyCoursePrescription",
    tags=["RadiotherapyCoursePrescription"],
)"""
