"""Custom ServiceRequest model with validation constraints."""

from pydantic import model_validator
from fhir.resources.servicerequest import ServiceRequest


class CustomServiceRequest(ServiceRequest):
    """ServiceRequest profile with conditional intent rules.

    - If no category: enforce IHE-RO (intent='order')
    - If category present: enforce CodeX rules.
    """

    @model_validator(mode="after")
    def check_constraints(cls, values: "CustomServiceRequest"):
        """Validate ServiceRequest constraints based on category."""
        intent = values.intent
        categories = values.category or []

        # Collect category codes from CodeableConcept objects
        codes = []
        for cat in categories:
            for coding in (cat.coding or []):
                codes.append(coding.code)

        # Intent rules
        if not codes:
            if intent != "order":
                raise ValueError("IHE-RO constraint: intent must be 'order' when no category is given")
        else:
            if "course-prescription" in codes and intent != "original-order":
                raise ValueError("CodeX constraint: course-prescription requires intent='original-order'")
            if "course-plan" in codes and intent != "plan":
                raise ValueError("CodeX constraint: course-plan requires intent='plan'")

        # Common constraints
        if not values.subject or not str(values.subject.reference).startswith("Patient/"):
            raise ValueError("Constraint: ServiceRequest.subject must reference a Patient")

        if not values.code or not values.code.concept or not values.code.concept.coding:
            raise ValueError("Constraint: ServiceRequest.code.concept.coding is required")

        return values
