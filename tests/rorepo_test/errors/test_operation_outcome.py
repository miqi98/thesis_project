import pytest
from rorepo.helpers.fhir_utils import Issue, ValidationException


# -----------------------------
# ISSUE STRUCTURE
# -----------------------------
def test_issue_structure():
    issue = Issue(message="Patient.identifier is required", code="required", location=["identifier"])

    assert issue.message == "Patient.identifier is required"
    assert issue.code == "required"
    assert issue.location == ["identifier"]


# -----------------------------
# VALIDATION EXCEPTION STRUCTURE
# -----------------------------
def test_validation_exception_contains_issues():
    issues = [
        Issue(message="Missing name", code="required", location=["name"]),
        Issue(message="Missing gender", code="required", location=["gender"]),
    ]

    exc = ValidationException(issues)

    assert exc.issues == issues
    assert len(exc.issues) == 2
    assert all(isinstance(i, Issue) for i in exc.issues)


# -----------------------------
# VALIDATION EXCEPTION RAISE
# -----------------------------
def test_validation_exception_is_raised():
    issues = [Issue(message="Error", code="invalid", location=["field"])]

    with pytest.raises(ValidationException) as exc:
        raise ValidationException(issues)

    assert exc.value.issues == issues


# -----------------------------
# OPTIONAL: OPERATION OUTCOME CONVERSION
# -----------------------------
def test_operation_outcome_conversion():
    """Only include this test if you have a function like:
    ValidationException.to_operation_outcome()
    """
    issues = [Issue(message="Missing birthDate", code="required", location=["birthDate"])]

    exc = ValidationException(issues)

    # If you have a method like exc.to_operation_outcome()
    if hasattr(exc, "to_operation_outcome"):
        outcome = exc.to_operation_outcome()

        assert outcome["resourceType"] == "OperationOutcome"
        assert "issue" in outcome
        assert outcome["issue"][0]["details"]["text"] == "Missing birthDate"
        assert outcome["issue"][0]["code"] == "required"
        assert outcome["issue"][0]["location"] == ["birthDate"]
