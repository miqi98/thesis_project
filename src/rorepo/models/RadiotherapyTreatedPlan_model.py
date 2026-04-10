"""Radiotherapy Treated Plan model with Codex constraints."""

from fhir.resources.procedure import Procedure
from pydantic import ConfigDict, model_validator
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


class RadiotherapyTreatedPlan(Procedure):
    """Procedure profile for Codex RT RadiotherapyTreatedPlan.

    This class enforces Codex constraints and can be extended
    with additional logic for slices, extensions, and terminology.
    """

    model_config = ConfigDict(extra="allow")

    @classmethod
    def check_codex_constraints(cls, values):
        """Check Codex constraints for RadiotherapyTreatedPlan."""
        errors = []

        # ---------------------------------------------------------
        # 1. meta.profile MUST include the Codex RT profile
        # ---------------------------------------------------------
        expected_profile = (
            "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treated-plan"
        )

        meta = values.get("meta")
        profiles = None
        if meta:
            if isinstance(meta, dict):
                profiles = meta.get("profile")
            else:
                profiles = getattr(meta, "profile", None)

        if not profiles or expected_profile not in profiles:
            errors.append(
                Issue(
                    message="RadiotherapyTreatedPlan.meta.profile must include the Codex RT profile",
                    code="invalid",
                    location=["meta", "profile"],
                )
            )

        # ---------------------------------------------------------
        # 2. status is required
        # ---------------------------------------------------------
        status = values.get("status")
        if not status:
            errors.append(
                Issue(
                    message="RadiotherapyTreatedPlan.status is required",
                    code="required",
                    location=["status"],
                )
            )

        # ---------------------------------------------------------
        # 3. code must be present and contain at least one coding
        # ---------------------------------------------------------
        code = values.get("code")
        if code is None:
            errors.append(
                Issue(
                    message="RadiotherapyTreatedPlan.code is required",
                    code="required",
                    location=["code"],
                )
            )
        else:
            coding_list = None

            if isinstance(code, dict):
                concept = code.get("coding")
                coding_list = concept
            else:
                coding_list = getattr(code, "coding", None)

            if not coding_list:
                errors.append(
                    Issue(
                        message="RadiotherapyTreatedPlan.code.coding is required",
                        code="required",
                        location=["code", "coding"],
                    )
                )

        # ---------------------------------------------------------
        # 4. subject must reference a Patient
        # ---------------------------------------------------------
        subject = values.get("subject")
        if not subject:
            errors.append(
                Issue(
                    message="RadiotherapyTreatedPlan.subject is required",
                    code="required",
                    location=["subject"],
                )
            )
        else:
            if isinstance(subject, dict):
                ref = subject.get("reference")
            else:
                ref = getattr(subject, "reference", None)

            if not ref or not ref.startswith("Patient/"):
                errors.append(
                    Issue(
                        message="RadiotherapyTreatedPlan.subject must reference a Patient",
                        code="invalid",
                        location=["subject"],
                    )
                )

        # ---------------------------------------------------------
        # 5. performedPeriod.start and performedPeriod.end are required
        # ---------------------------------------------------------
        performed = values.get("performedPeriod")
        if not performed:
            errors.append(
                Issue(
                    message="RadiotherapyTreatedPlan.performedPeriod is required",
                    code="required",
                    location=["performedPeriod"],
                )
            )
        else:
            start = performed.get("start") if isinstance(performed, dict) else getattr(performed, "start", None)
            end = performed.get("end") if isinstance(performed, dict) else getattr(performed, "end", None)

            if not start:
                errors.append(
                    Issue(
                        message="performedPeriod.start is required",
                        code="required",
                        location=["performedPeriod", "start"],
                    )
                )
            if not end:
                errors.append(
                    Issue(
                        message="performedPeriod.end is required",
                        code="required",
                        location=["performedPeriod", "end"],
                    )
                )

        # ---------------------------------------------------------
        # 6. partOf must reference the RadiotherapyPlan Procedure
        # ---------------------------------------------------------
        part_of = values.get("partOf")
        if not part_of:
            errors.append(
                Issue(
                    message="RadiotherapyTreatedPlan.partOf is required (must reference RadiotherapyPlan)",
                    code="required",
                    location=["partOf"],
                )
            )

        # ---------------------------------------------------------
        # 7. identifier slices: displayName (usual) and official
        # ---------------------------------------------------------
        identifiers = values.get("identifier") or []
        has_display_name = False
        has_official = False

        for idx, ident in enumerate(identifiers):
            if isinstance(ident, dict):
                use = ident.get("use")
                system = ident.get("system")
                val = ident.get("value")
            else:
                use = getattr(ident, "use", None)
                system = getattr(ident, "system", None)
                val = getattr(ident, "value", None)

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
                if not val:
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
                if not val:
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

        if errors:
            raise_validation_error(errors, values)

        return values

    @model_validator(mode="before")
    def validate_model(cls, values):
        """Validate the model by checking Codex constraints."""
        return cls.check_codex_constraints(values)
