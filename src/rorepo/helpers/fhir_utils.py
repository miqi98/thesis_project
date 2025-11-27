"""Helper functions for FHIR operations."""

def operation_outcome(message: str, code: str = "invalid", severity: str = "error"):
    """Create an OperationOutcome resource for error responses."""
    return {
        "resourceType": "OperationOutcome",
        "issue": [{"severity": severity, "code": code, "details": {"text": message}}],
    }
