"""RadiotherapyTreatmentSession medel layer."""

from fhir.resources.encounter import Encounter
from pydantic import ConfigDict, model_validator
from rorepo.helpers.fhir_utils import Issue, raise_validation_error


class RadiotherapyTreatmentSession(Encounter):
    """Codex Radiotherapy Treatment Session profile based on Encounter."""

    model_config = ConfigDict(extra="allow")

    @model_validator(mode="before")
    def codex_constraints(cls, values):
        """Adding codex contraints."""
        errors = []

        # ---------------------------------------------------------
        # Helper: extract Coding dicts from CodeableConcept or CodeableReference
        # ---------------------------------------------------------
        def extract_codings(items):
            codings = []
            for item in items or []:
                # --- dict mode ---
                if isinstance(item, dict):
                    if "coding" in item:
                        codings.extend(item["coding"])
                    if "concept" in item and item["concept"] and "coding" in item["concept"]:
                        codings.extend(item["concept"]["coding"])

                # --- model-object mode ---
                else:
                    # CodeableConcept
                    if hasattr(item, "coding") and item.coding:
                        codings.extend(item.coding)

                    # CodeableReference
                    if hasattr(item, "concept") and item.concept and item.concept.coding:
                        codings.extend(item.concept.coding)

            return codings

        # ---------------------------------------------------------
        # 1. class_fhir (alias: "class") standard ActEncounterCode values
        # ---------------------------------------------------------
        class_list = values.get("class") or values.get("class_fhir")

        if class_list:
            class_item = class_list[0]  # CodeableConcept

            # dict mode
            if isinstance(class_item, dict):
                coding_list = class_item.get("coding", [])
                code = coding_list[0].get("code") if coding_list else None

            else:
                # model-object mode
                coding_list = class_item.coding or []
                code = coding_list[0].code if coding_list else None

            allowed_classes = {"AMB", "EMER", "FLD", "HH", "IMP", "ACUTE", "NONAC", "OBSENC", "PRENC", "SS", "VR"}
            if code not in allowed_classes:
                errors.append(
                    Issue(
                        message=f"Encounter.class code '{code}' is not in the standard ActEncounterCode value set.",
                        code="value",
                        location=["class"],
                    )
                )

        # ---------------------------------------------------------
        # 2. status must be a valid FHIR Encounter.status value
        # ---------------------------------------------------------
        # FHIR Encounter.status allowed values as of R4: 'planned', ' arrived',
        # 'triaged', 'in-progress', 'onleave', 'finished', 'cancelled', 'entered-in-error', 'unknown'
        allowed_statuses = {
            "planned",
            "arrived",
            "triaged",
            "in-progress",
            "onleave",
            "finished",
            "cancelled",
            "entered-in-error",
            "unknown",
        }
        status = values.get("status")
        if status not in allowed_statuses:
            errors.append(
                Issue(
                    message=f"Encounter.status must be one of {sorted(allowed_statuses)}, not '{status}'",
                    code="value",
                    location=["status"],
                )
            )

        # ---------------------------------------------------------
        # 3. subject must reference a Patient
        # ---------------------------------------------------------
        subject = values.get("subject")
        if isinstance(subject, dict):
            ref = subject.get("reference", "")
        else:
            ref = getattr(subject, "reference", "")

        if not ref.startswith("Patient/"):
            errors.append(
                Issue(message="Encounter.subject must reference a Patient", code="required", location=["subject"])
            )

        # ---------------------------------------------------------
        # 4. type must include SNOMED 108290001
        # ---------------------------------------------------------
        type_items = values.get("type", [])
        type_codes = {c.get("code") if isinstance(c, dict) else c.code for c in extract_codings(type_items)}

        if "108290001" not in type_codes:
            errors.append(
                Issue(
                    message="Encounter.type must include SNOMED code '108290001' (Radiotherapy treatment planning)",
                    code="value",
                    location=["type"],
                )
            )

        # ---------------------------------------------------------
        # 5. serviceType must include SNOMED 127787004
        # ---------------------------------------------------------
        service_items = values.get("serviceType", [])
        service_codings = extract_codings(service_items)

        def get_code(c):
            return c.get("code") if isinstance(c, dict) else c.code

        def get_system(c):
            return c.get("system") if isinstance(c, dict) else c.system

        if not any(get_system(c) == "http://snomed.info/sct" and get_code(c) == "127787004" for c in service_codings):
            errors.append(
                Issue(
                    message="Encounter.serviceType must include SNOMED '127787004' (Radiotherapy procedure)",
                    code="value",
                    location=["serviceType"],
                )
            )

        # ---------------------------------------------------------
        # 6. location must reference a Location
        # ---------------------------------------------------------
        loc_list = values.get("location")

        if not loc_list:
            errors.append(Issue(message="Encounter.location is required", code="required", location=["location"]))
        else:
            loc = loc_list[0] if isinstance(loc_list, list) else loc_list

            # dict mode
            if isinstance(loc, dict):
                loc_ref = loc.get("location", {}).get("reference")
            else:
                # model-object mode
                loc_ref = getattr(loc.location, "reference", None)

            if not loc_ref or not loc_ref.startswith("Location/"):
                errors.append(
                    Issue(message="Encounter.location must reference a Location", code="value", location=["location"])
                )

        # ---------------------------------------------------------
        # 7. basedOn must reference RadiotherapyPlannedPhase
        # ---------------------------------------------------------
        based_on = values.get("basedOn", [])

        for ref in based_on:
            if isinstance(ref, dict):
                ref_str = ref.get("reference", "")
            else:
                ref_str = getattr(ref, "reference", "")

            if not ref_str.startswith("RadiotherapyPlannedPhase/"):
                errors.append(
                    Issue(
                        message="Encounter.basedOn must reference RadiotherapyPlannedPhase",
                        code="value",
                        location=["basedOn"],
                    )
                )

        # ---------------------------------------------------------
        # Raise errors if any
        # ---------------------------------------------------------
        if errors:
            raise_validation_error(errors, values)

        return values
