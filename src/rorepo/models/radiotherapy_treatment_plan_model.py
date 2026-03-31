"""Creation of Treatment plan based on our custom ServiceRequest."""

from pydantic import model_validator
from rorepo.models.service_request_model import CustomServiceRequest
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


class RadiotherapyTreatmentPlan(CustomServiceRequest):
    """CodeX Radiotherapy Treatment Plan profile.

    This class represents the CodeX Radiotherapy Treatment Plan profile.
    """

    @model_validator(mode="before")
    def check_codex_constraints(cls, values):
        """Validate CodeX-specific constraints for RadiotherapyTreatmentPlan."""
        errors = []

        # ---------------------------------------------------------------------
        # Helper functions (dict + FHIR object safe)
        # ---------------------------------------------------------------------
        def get_field(obj, field, default=None):
            if obj is None:
                return default
            if isinstance(obj, dict):
                return obj.get(field, default)
            return getattr(obj, field, default)

        def get_list(obj, field):
            val = get_field(obj, field, [])
            return val or []

        def get_url(ext):
            return get_field(ext, "url")

        # ---------------------------------------------------------------------
        # 0. intent must be 'filler-order'
        # ---------------------------------------------------------------------
        intent = values.get("intent")
        if intent != "filler-order":
            errors.append(
                Issue(
                    message="CodeX constraint: intent must be 'filler-order' for RadiotherapyTreatmentPlan",
                    code="invalid",
                    location=["intent"],
                )
            )

        # ---------------------------------------------------------------------
        # 1. meta.profile must include CodeX Treatment Plan profile
        # ---------------------------------------------------------------------
        CODEX_TP_PROFILE = (
            "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
        )
        meta = values.get("meta")
        profiles = get_field(meta, "profile", []) or []
        if CODEX_TP_PROFILE not in profiles:
            errors.append(
                Issue(
                    message="CodeX constraint: meta.profile must include the RadiotherapyTreatmentPlan profile URL",
                    code="required",
                    location=["meta", "profile"],
                )
            )

        # ---------------------------------------------------------------------
        # 2. status must be one of CodeX allowed values
        # ---------------------------------------------------------------------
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

        # ---------------------------------------------------------------------
        # 3. category must include SNOMED 1255724003 'treatment plan'
        # ---------------------------------------------------------------------
        categories = values.get("category", []) or []
        has_valid_category = False
        for cat in categories:
            codings = get_list(cat, "coding")
            for coding in codings:
                system = get_field(coding, "system")
                code_val = get_field(coding, "code")
                display = get_field(coding, "display")
                if system == "http://snomed.info/sct" and code_val == "1255724003" and display == "treatment plan":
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

        # ---------------------------------------------------------------------
        # 4. code.concept.coding must have system/code/display
        # ---------------------------------------------------------------------
        code_obj = values.get("code")
        concept = get_field(code_obj, "concept", {}) or {}
        codings = get_list(concept, "coding")
        for idx, coding in enumerate(codings):
            system = get_field(coding, "system")
            code_val = get_field(coding, "code")
            display = get_field(coding, "display")

            if not system:
                errors.append(
                    Issue(
                        message="CodeX constraint: code.concept.coding.system is required",
                        code="required",
                        location=["code", "concept", "coding", idx, "system"],
                    )
                )
            if not code_val:
                errors.append(
                    Issue(
                        message="CodeX constraint: code.concept.coding.code is required",
                        code="required",
                        location=["code", "concept", "coding", idx, "code"],
                    )
                )
            if not display:
                errors.append(
                    Issue(
                        message="CodeX constraint: code.concept.coding.display is required",
                        code="required",
                        location=["code", "concept", "coding", idx, "display"],
                    )
                )

        # ---------------------------------------------------------------------
        # 5. identifier slices: displayName (usual) and official
        # ---------------------------------------------------------------------
        identifiers = values.get("identifier", []) or []
        has_display_name = False
        has_official = False

        for idx, ident in enumerate(identifiers):
            use = get_field(ident, "use")
            system = get_field(ident, "system")
            value = get_field(ident, "value")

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

        # ---------------------------------------------------------------------
        # 6. extensions: modality + fractions-planned
        # ---------------------------------------------------------------------
        extensions = values.get("extension", []) or []

        # 6a. modality extension
        MODALITY_URL = (
            "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-modality"
        )

        modality_ext = next((e for e in extensions if get_url(e) == MODALITY_URL), None)

        if not modality_ext:
            errors.append(
                Issue(
                    message="CodeX constraint: modality extension is required",
                    code="required",
                    location=["extension", "modality"],
                )
            )
        else:
            cc = get_field(modality_ext, "valueCodeableConcept", {}) or {}
            codings = get_list(cc, "coding")
            for idx, coding in enumerate(codings):
                system = get_field(coding, "system")
                code_val = get_field(coding, "code")
                display = get_field(coding, "display")

                if not system:
                    errors.append(
                        Issue(
                            message="Modality coding.system is required",
                            code="required",
                            location=["extension", "modality", "coding", idx, "system"],
                        )
                    )
                if not code_val:
                    errors.append(
                        Issue(
                            message="Modality coding.code is required",
                            code="required",
                            location=["extension", "modality", "coding", idx, "code"],
                        )
                    )
                if not display:
                    errors.append(
                        Issue(
                            message="Modality coding.display is required",
                            code="required",
                            location=["extension", "modality", "coding", idx, "display"],
                        )
                    )

        # 6b. fractions-planned extension
        FRACTIONS_URL = (
            "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-fractions-planned"
        )

        fractions_ext = next((e for e in extensions if get_url(e) == FRACTIONS_URL), None)
        value_pi = get_field(fractions_ext, "valuePositiveInt")

        if not value_pi or value_pi <= 0:
            errors.append(
                Issue(
                    message="CodeX constraint: radiotherapy-fractions-planned must be a positive integer",
                    code="invalid",
                    location=["extension", "fractions-planned"],
                )
            )

        # ---------------------------------------------------------------------
        # 7. basedOn must reference a ServiceRequest (CoursePrescription)
        # ---------------------------------------------------------------------
        based_on = values.get("basedOn", []) or []
        has_valid_based_on = False

        for ref in based_on:
            ref_str = get_field(ref, "reference", "")
            if isinstance(ref_str, str) and ref_str.startswith("ServiceRequest/"):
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

        # ---------------------------------------------------------------------
        # 8. replaces must reference a ServiceRequest
        # ---------------------------------------------------------------------
        replaces = values.get("replaces", []) or []
        for ref in replaces:
            ref_str = get_field(ref, "reference", "")
            if not (isinstance(ref_str, str) and ref_str.startswith("ServiceRequest/")):
                errors.append(
                    Issue(
                        message="CodeX constraint: replaces must reference a ServiceRequest",
                        code="invalid",
                        location=["replaces"],
                    )
                )

        # ---------------------------------------------------------------------
        # Final error raise
        # ---------------------------------------------------------------------
        if errors:
            raise_validation_error(errors, values)

        return values
