# src/rorepo/helpers/fhir_utils.py
def operation_outcome(message: str, code: str = "invalid", severity: str = "error"):
    return {
        "resourceType": "OperationOutcome",
        "issue": [{"severity": severity, "code": code, "details": {"text": message}}],
    }
