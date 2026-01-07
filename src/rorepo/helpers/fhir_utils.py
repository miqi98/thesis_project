"""Mostly to intercept HTTP normal error  and transform them into opeartion outcome."""


class Issue:
    """create a class to handle the message error from the validator."""

    def __init__(self, message: str, code: str = "invalid", location: list[str] | None = None):
        """Create the class so that i can stuck more easily the issue and  manipulate them."""
        self.message = message
        self.code = code
        self.location = location or []

    def to_dict(self):
        """Parse the the message error into a right dict format."""
        return {
            "message": self.message,
            "code": self.code,
            "location": self.location,
        }


class ValidationException(Exception):
    """The class is the one that intercept the error and format them."""

    def __init__(self, issues: list[Issue], status_code: int = 422):
        """Initialize the Issue with a message."""
        self.issues = issues
        self.status_code = status_code

    def to_operation_outcome(self):
        """Use the issue class to  create the operationoutcome."""
        return {
            "resourceType": "OperationOutcome",
            "issue": [
                {
                    "severity": "error",
                    "code": issue.code,
                    "details": {"text": issue.message},
                    "location": issue.location,
                }
                for issue in self.issues
            ],
        }
