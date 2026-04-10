"""Mostly to intercept HTTP normal error  and transform them into opeartion outcome."""

from typing import Any
from pydantic_core import ValidationError, InitErrorDetails


class Issue:
    """create a class to handle the message error from the validator."""

    def __init__(
        self,
        message: str | None = None,
        code: str = "invalid",
        location: list[str] | None = None,
        severity: str = "error",
        diagnostics: str | None = None,
        expression: list[str] | None = None,
    ):
        """Create the class so that i can stuck more easily the issue and  manipulate them."""
        self.message = message or diagnostics
        self.code = code
        self.location = location or expression or []
        self.severity = severity
        self.diagnostics = diagnostics
        self.expression = expression

    def to_dict(self):
        """Parse the the message error into a right dict format."""
        return {
            "message": self.message or "",
            "code": self.code,
            "location": self.location,
        }


def raise_validation_error(issues: list["Issue"], input_value: Any) -> None:
    """Raise a Pydantic ValidationError from a list of Issues."""
    errors: list[InitErrorDetails] = []
    for issue in issues:
        errors.append(
            {"type": "value_error", "loc": tuple(issue.location), "input": input_value, "ctx": {"error": issue.message}}
        )
    raise ValidationError.from_exception_data("Validation Error", errors)
