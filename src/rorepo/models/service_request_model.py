"""Creation of the custom service request."""

from fhir.resources.servicerequest import ServiceRequest
from pydantic import model_validator
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


class CustomServiceRequest(ServiceRequest):
    """ServiceRequest profile with IHE-RO constraints. Not Codex profile but is more of of a general.

    On this class i can add more contrain to make it a profile.
    """

    @model_validator(mode="before")
    def check_constraints(cls, values):
        """Adding contrains."""
        errors = []
        allowed_intents = ["order", "plan", "original-order", "reflex-order", "filler-order", "instance-order"]

        intent = values.get("intent")
        if not intent:
            errors.append(
                Issue(message="Constraint: ServiceRequest.intent is required", code="required", location=["intent"])
            )
        elif intent not in allowed_intents:
            errors.append(
                Issue(
                    message=f"ServiceRequest.intent must be one of {', '.join(allowed_intents)}",
                    code="invalid",
                    location=["intent"],
                )
            )
        intent = values.get("intent")

        allowed_status = ["draft", "active", "on-hold", "revoked", "completed", "entered-in-error", "unknown"]

        status = values.get("status")
        if not status:
            errors.append(
                Issue(message="Constraint: ServiceRequest.status is required", code="required", location=["status"])
            )
        elif status not in allowed_status:
            errors.append(
                Issue(
                    message=f"ServiceRequest.status must be one of {', '.join(allowed_status)}",
                    code="invalid",
                    location=["status"],
                )
            )

        subject = values.get("subject")
        if not subject:
            errors.append(
                Issue(message="Constraint: ServiceRequest.subject is required", code="required", location=["subject"])
            )
        else:
            # Case 1: dict (mode="before")
            if isinstance(subject, dict):
                ref = subject.get("reference")

            # Case 2: FHIR Reference object (assignment validation)
            else:
                ref = getattr(subject, "reference", None)

            if not ref or not ref.startswith("Patient/"):
                errors.append(
                    Issue(
                        message="Constraint: ServiceRequest.subject must reference a Patient",
                        code="invalid",
                        location=["subject"],
                    )
                )

        # code (R5 dict-based)
        code = values.get("code")
        if not code:
            errors.append(
                Issue(message="Constraint: ServiceRequest.code is required", code="required", location=["code"])
            )
        else:
            # Case 1: dict (mode="before")
            if isinstance(code, dict):
                concept = code.get("concept")
                coding_list = concept.get("coding") if concept else None

            # Case 2: FHIR CodeableConcept object
            else:
                concept = getattr(code, "concept", None)
                coding_list = getattr(concept, "coding", None) if concept else None

            if not coding_list or len(coding_list) == 0:
                errors.append(
                    Issue(
                        message="Constraint: ServiceRequest.code.coding is required", code="required", location=["code"]
                    )
                )
        if errors:
            raise_validation_error(errors, values)

        # Delegate validation to RadiotherapyTreatmentPlan if intent is
        # 'filler-order' and the modality extension is present
        intent = values.get("intent")
        extensions = values.get("extension", []) or []
        modality_url = (
            "http://hl7.org/fhir/us/codex-radiation-therapy/"
            "StructureDefinition/codexrt-radiotherapy-modality-and-technique"
        )
        has_modality_ext = False

        for ext in extensions:
            ext_url = ext.get("url") if isinstance(ext, dict) else getattr(ext, "url", None)
            if ext_url == modality_url:
                has_modality_ext = True
                break

        if intent == "filler-order" and has_modality_ext:
            # Defer import to avoid circular dependency
            from rorepo.models.radiotherapy_treatment_plan_model import RadiotherapyTreatmentPlan

            # This now calls the @classmethod, which works correctly
            return RadiotherapyTreatmentPlan.check_codex_constraints(values)

        return values
