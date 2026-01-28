"""Creation of Treatment plan base on our custom servicerequest."""

from rorepo.models.service_request_model import CustomServiceRequest
from rorepo.helpers.fhir_utils import Issue, ValidationException
from pydantic import model_validator


class RadiotherapyTreatmentPlan(CustomServiceRequest):
    """CodeX Radiotherapy Treatment Plan profile.

    This class represents the CodeX Radiotherapy Treatment Plan profile.
    """

    @model_validator(mode="before")
    def check_codex_constraints(cls, values):
        """Validate CodeX-specific constraints for RadiotherapyTreatmentPlan."""
        errors = []

        # 1. meta.profile must include CodeX Treatment Plan profile
        CODEX_TP_PROFILE = (
            "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
        )
        profiles = values.get("meta", {}).get("profile", [])
        if CODEX_TP_PROFILE not in profiles:
            errors.append(
                Issue(
                    message="CodeX constraint: meta.profile must include the RadiotherapyTreatmentPlan profile URL",
                    code="required",
                    location=["meta", "profile"],
                )
            )

        # 2. intent must be 'plan'
        if values.get("intent") != "plan":
            errors.append(Issue(message="CodeX constraint: intent must be 'plan'", code="invalid", location=["intent"]))

        # 3. status must be one of CodeX allowed values
        allowed_status = {"draft", "active", "completed", "revoked", "on-hold"}
        status = values.get("status")
        if status and status not in allowed_status:
            errors.append(
                Issue(
                    message=f"CodeX constraint: status must be one of {sorted(allowed_status)}",
                    code="invalid",
                    location=["status"],
                )
            )

        # 4. category must include SNOMED 1255724003 'treatment plan'
        categories = values.get("category", [])
        has_valid_category = False
        for cat in categories:
            for coding in cat.get("coding", []):
                if (
                    coding.get("system") == "http://snomed.info/sct"
                    and coding.get("code") == "1255724003"
                    and coding.get("display") == "treatment plan"
                ):
                    has_valid_category = True
                    break
            if has_valid_category:
                break
        if not has_valid_category:
            errors.append(
                Issue(
                    message="CodeX constraint: category must include SNOMED 1255724003 ('treatment plan')",
                    code="invalid",
                    location=["category"],
                )
            )

        # 5. code must have system/code/display in each coding
        code = values.get("code", {}).get("concept", {})
        for idx, coding in enumerate(code.get("coding", [])):
            if not coding.get("system"):
                errors.append(
                    Issue(
                        message="CodeX constraint: code.concept.coding.system is required",
                        code="required",
                        location=["code", "concept", "coding", idx, "system"],
                    )
                )
            if not coding.get("code"):
                errors.append(
                    Issue(
                        message="CodeX constraint: code.concept.coding.code is required",
                        code="required",
                        location=["code", "concept", "coding", idx, "code"],
                    )
                )
            if not coding.get("display"):
                errors.append(
                    Issue(
                        message="CodeX constraint: code.concept.coding.display is required",
                        code="required",
                        location=["code", "concept", "coding", idx, "display"],
                    )
                )

        # 6. identifier slices: displayName and official
        identifiers = values.get("identifier", [])
        has_display_name = False
        has_official = False
        for idx, ident in enumerate(identifiers):
            use = ident.get("use")
            system = ident.get("system")
            value = ident.get("value")

            if use == "usual":
                has_display_name = True
                if not system:
                    errors.append(
                        Issue(
                            message="Identifier:displayName must have system",
                            code="required",
                            location=["identifier", idx, "system"],
                        )
                    )
                if not value:
                    errors.append(
                        Issue(
                            message="Identifier:displayName must have value",
                            code="required",
                            location=["identifier", idx, "value"],
                        )
                    )

            elif use == "official":
                has_official = True
                if not system:
                    errors.append(
                        Issue(
                            message="Identifier:official must have system",
                            code="required",
                            location=["identifier", idx, "system"],
                        )
                    )
                if not value:
                    errors.append(
                        Issue(
                            message="Identifier:official must have value",
                            code="required",
                            location=["identifier", idx, "value"],
                        )
                    )

        if not has_display_name:
            errors.append(
                Issue(
                    message="CodeX constraint: identifier must include a displayName slice (use = 'usual')",
                    code="required",
                    location=["identifier"],
                )
            )

        if not has_official:
            errors.append(
                Issue(
                    message="CodeX constraint: identifier must include an official slice (use = 'official')",
                    code="required",
                    location=["identifier"],
                )
            )

        # 7. modality extension
        MODALITY_URL = (
            "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-modality"
        )
        extensions = values.get("extension", [])
        modality_ext = next((e for e in extensions if e.get("url") == MODALITY_URL), None)
        if not modality_ext:
            errors.append(
                Issue(
                    message="CodeX constraint: modality extension is required",
                    code="required",
                    location=["extension", "modality"],
                )
            )
        else:
            cc = modality_ext.get("valueCodeableConcept", {})
            for idx, coding in enumerate(cc.get("coding", [])):
                if not coding.get("system"):
                    errors.append(
                        Issue(
                            message="Modality coding.system is required",
                            code="required",
                            location=["extension", "modality", "coding", idx, "system"],
                        )
                    )
                if not coding.get("code"):
                    errors.append(
                        Issue(
                            message="Modality coding.code is required",
                            code="required",
                            location=["extension", "modality", "coding", idx, "code"],
                        )
                    )
                if not coding.get("display"):
                    errors.append(
                        Issue(
                            message="Modality coding.display is required",
                            code="required",
                            location=["extension", "modality", "coding", idx, "display"],
                        )
                    )

        # 8. fractions-planned extension
        FRACTIONS_URL = (
            "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-fractions-planned"
        )
        fractions_ext = next((e for e in extensions if e.get("url") == FRACTIONS_URL), None)
        if not fractions_ext or fractions_ext.get("valuePositiveInt", 0) <= 0:
            errors.append(
                Issue(
                    message="CodeX constraint: radiotherapy-fractions-planned must be a positive integer",
                    code="invalid",
                    location=["extension", "fractions-planned"],
                )
            )

        # 9. basedOn must reference CoursePrescription
        based_on = values.get("basedOn", [])
        has_valid_based_on = False
        for ref in based_on:
            ref_str = ref.get("reference", "")
            if ref_str.startswith("ServiceRequest/"):
                has_valid_based_on = True
                break
        if not has_valid_based_on:
            errors.append(
                Issue(
                    message="CodeX constraint: basedOn must reference a RadiotherapyCoursePrescription",
                    code="invalid",
                    location=["basedOn"],
                )
            )

        # 10. replaces must reference a ServiceRequest
        for ref in values.get("replaces", []):
            ref_str = ref.get("reference", "")
            if not ref_str.startswith("ServiceRequest/"):
                errors.append(
                    Issue(
                        message="CodeX constraint: replaces must reference a ServiceRequest",
                        code="invalid",
                        location=["replaces"],
                    )
                )

        if errors:
            raise ValidationException(errors)

        return values
