"""Radiotherapy Course Prescription model."""

from src.rorepo.models.service_request_model import CustomServiceRequest
from pydantic import model_validator


class RadiotherapyCoursePrescription(CustomServiceRequest):
    """Radiotherapy Course Prescription profile (CodeX RT, FHIR R5).

    Extends CustomServiceRequest with CodeX-specific constraints.
    """

    @model_validator(mode="after")
    def check_codex_constraints(cls, values):
        """Validate CodeX-specific constraints for radiotherapy course prescription."""
        # 1. Intent must be 'original-order'
        if values.intent != "original-order":
            raise ValueError("CodeX constraint: intent must be 'original-order'")

        # 2. Status must be present
        if not values.status:
            raise ValueError("CodeX constraint: status is required")

        # 3. Category must include radiotherapy course-prescription
        categories = values.category or []
        has_rt_category = any(
            coding.code == "course-prescription"
            for cat in categories
            for coding in cat.coding or []
        )
        if not has_rt_category:
            raise ValueError("CodeX constraint: category must include radiotherapy course-prescription")

        # 4. Modality and technique extensions must be present
        extensions = values.extension or []
        modality_present = any("codexrt-modality" in ext.url for ext in extensions)
        technique_present = any("codexrt-technique" in ext.url for ext in extensions)

        if not (modality_present and technique_present):
            raise ValueError("CodeX constraint: modality and technique extensions are required")

        # 5. Code must be present under CodeableReference.concept.coding
        code = values.code
        if not code or not code.concept or not code.concept.coding:
            raise ValueError("CodeX constraint: ServiceRequest.code.concept.coding is required")

        return values
