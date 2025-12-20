"""Utilities for handling FHIR OperationOutcome resources in error responses."""

from fastapi.responses import JSONResponse


def operation_outcome(message: str, code: str = "invalid", severity: str = "error"):
    """Create an OperationOutcome resource for error responses."""
    return {
        "resourceType": "OperationOutcome",
        "issue": [{"severity": severity, "code": code, "details": {"text": message}}],
    }


def raise_operation_outcome(message: str, code: str = "invalid", severity: str = "error", status_code: int = 400):
    """Return a JSONResponse with OperationOutcome as the full body and correct HTTP status."""
    outcome = operation_outcome(message, code=code, severity=severity)
    return JSONResponse(status_code=status_code, content=outcome)


def handle_validation_error(exc: Exception, status_code: int = 400) -> JSONResponse:
    """Convert a ValidationError or ValueError into an OperationOutcome and return JSONResponse."""
    if hasattr(exc, "errors"):  # Pydantic ValidationError
        issues = []
        inferred_status = 422  # default

        for err in exc.errors():
            if err["type"] == "value_error.missing":
                code = "required"
                inferred_status = 422
            else:
                code = "invalid"
                inferred_status = 400

            issues.append(
                {"severity": "error", "code": code, "details": {"text": err["msg"]}, "location": err.get("loc", [])}
            )

        outcome = {"resourceType": "OperationOutcome", "issue": issues}
        return JSONResponse(status_code=status_code or inferred_status, content=outcome)

    else:  # plain ValueError
        outcome = operation_outcome(str(exc), code="invalid", severity="error")
        return JSONResponse(status_code=status_code or 400, content=outcome)
