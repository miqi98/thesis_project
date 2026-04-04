"""Testing the contraints from codex using pytest."""

import copy
import pytest
from pydantic import ValidationError
from rorepo.models.radiotherapy_treatment_plan_model import RadiotherapyTreatmentPlan


"""
Tests for radiotherapy treatment plan constraints.
"""

BASE_PLAN = {
    "resourceType": "ServiceRequest",
    "meta": {
        "profile": [
            "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
        ]
    },
    "extension": [
        {
            "url": "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-modality-and-technique",
            "valueCodeableConcept": {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "1156506007",
                        "display": "External beam radiation therapy using photons",
                    }
                ]
            },
        },
        {
            "url": "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-fractions-planned",
            "valuePositiveInt": 5,
        },
    ],
    "identifier": [
        {"use": "usual", "system": "http://hospital.org/identifiers/plan-display", "value": "Plan A"},
        {"use": "official", "system": "http://hospital.org/identifiers/plan-official", "value": "12345"},
    ],
    "status": "active",
    "intent": "filler-order",
    "category": [{"coding": [{"system": "http://snomed.info/sct", "code": "1255724003", "display": "treatment plan"}]}],
    "code": {
        "concept": {
            "coding": [
                {"system": "http://snomed.info/sct", "code": "1255724003", "display": "Radiotherapy treatment plan"}
            ]
        }
    },
    "subject": {"reference": "Patient/example-patient-001"},
    "basedOn": [{"reference": "ServiceRequest/course-prescription-001"}],
}


# -----------------------------
# META.PROFILE
# -----------------------------
def test_missing_codex_profile():
    """Test that missing META.profile does NOT fail validation (it is a SHOULD, not a SHALL)."""
    data = copy.deepcopy(BASE_PLAN)
    del data["meta"]["profile"]

    # Should NOT raise a ValidationError, as meta.profile is not strictly required
    plan = RadiotherapyTreatmentPlan(**data)
    assert plan.meta is None or plan.meta.profile is None


# -----------------------------
# INTENT
# -----------------------------
def test_invalid_intent_not_filler_order():
    """Test that an intent other than 'filler-order' fails validation."""
    data = copy.deepcopy(BASE_PLAN)
    data["intent"] = "plan"  # This is the incorrect value mentioned by the teacher

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("intent must be 'filler-order'" in e["msg"] for e in errors)


# -----------------------------
# STATUS
# -----------------------------
def test_invalid_status():
    """Test for the status."""
    data = copy.deepcopy(BASE_PLAN)
    data["status"] = "unknown"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("status must be one of" in e["msg"] for e in errors)


# -----------------------------
# CODE
# -----------------------------
def test_missing_code_concept_details():
    """Test that code.concept.coding requires system, code, and display."""
    data = copy.deepcopy(BASE_PLAN)
    # Remove the 'display' from the coding to trigger the validation error
    del data["code"]["concept"]["coding"][0]["display"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("code.concept.coding.display is required" in e["msg"] for e in errors)


def test_code_concept_missing_system_and_code():
    """Test that missing system or code in code.concept.coding raises validation error."""
    data_sys = copy.deepcopy(BASE_PLAN)
    del data_sys["code"]["concept"]["coding"][0]["system"]

    with pytest.raises(ValidationError) as exc_sys:
        RadiotherapyTreatmentPlan(**data_sys)

    assert any("code.concept.coding.system is required" in e["msg"] for e in exc_sys.value.errors())

    data_code = copy.deepcopy(BASE_PLAN)
    del data_code["code"]["concept"]["coding"][0]["code"]

    with pytest.raises(ValidationError) as exc_code:
        RadiotherapyTreatmentPlan(**data_code)

    assert any("code.concept.coding.code is required" in e["msg"] for e in exc_code.value.errors())


# -----------------------------
# CATEGORY
# -----------------------------
def test_missing_treatment_plan_category():
    """Test for the presence of the category."""
    data = copy.deepcopy(BASE_PLAN)
    data["category"][0]["coding"][0]["code"] = "wrong-category"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("category must include SNOMED" in e["msg"] for e in errors)


# -----------------------------
# MODALITY EXTENSION
# -----------------------------
def test_missing_modality_extension():
    """Test for the presence of the modality."""
    data = copy.deepcopy(BASE_PLAN)
    data["extension"] = [e for e in data["extension"] if "codexrt-radiotherapy-modality-and-technique" not in e["url"]]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("modality extension is required" in e["msg"] for e in errors)


def test_modality_extension_missing_coding_details():
    """Test that missing system, code, or display in modality coding raises validation error."""
    data = copy.deepcopy(BASE_PLAN)
    for ext in data["extension"]:
        if "codexrt-radiotherapy-modality-and-technique" in ext["url"]:
            del ext["valueCodeableConcept"]["coding"][0]["system"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("Modality coding.system is required" in e["msg"] for e in errors)


def test_missing_fractions_planned():
    """Test for the presence of fractions-planned extension."""
    data = copy.deepcopy(BASE_PLAN)
    data["extension"] = [e for e in data["extension"] if "codexrt-radiotherapy-fractions-planned" not in e["url"]]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("radiotherapy-fractions-planned" in e["msg"] for e in errors)


def test_fractions_planned_invalid_value():
    """Test that fractions-planned <= 0 raises validation error."""
    data = copy.deepcopy(BASE_PLAN)
    for ext in data["extension"]:
        if "codexrt-radiotherapy-fractions-planned" in ext["url"]:
            ext["valuePositiveInt"] = 0

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("radiotherapy-fractions-planned must be a positive integer" in e["msg"] for e in errors)


# -----------------------------
# BASEDON
# -----------------------------
def test_missing_basedon():
    """Test on basedon presence."""
    data = copy.deepcopy(BASE_PLAN)
    del data["basedOn"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("basedOn must reference" in e["msg"] for e in errors)


def test_basedon_wrong_reference_type():
    """Test on rightfulness of the basedon."""
    data = copy.deepcopy(BASE_PLAN)
    data["basedOn"][0]["reference"] = "Patient/wrong-reference"

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("basedOn must reference" in e["msg"] for e in errors)


# -----------------------------
# REPLACES
# -----------------------------
def test_replaces_wrong_reference_type():
    """Test for the reference."""
    data = copy.deepcopy(BASE_PLAN)
    data["replaces"] = [{"reference": "Patient/wrong-reference"}]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("replaces must reference" in e["msg"] for e in errors)


# -----------------------------
# IDENTIFIERS
# -----------------------------
def test_missing_identifier_slices():
    """Test for the presence of required identifier slices."""
    data = copy.deepcopy(BASE_PLAN)
    data["identifier"] = []  # Remove all identifiers

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("displayName slice" in e["msg"] for e in errors)
    assert any("official slice" in e["msg"] for e in errors)


def test_identifier_missing_system_or_value():
    """Test that missing system or value in usual/official identifiers raises validation error."""
    data = copy.deepcopy(BASE_PLAN)
    # Remove system from the 'usual' identifier
    del data["identifier"][0]["system"]
    # Remove value from the 'official' identifier
    del data["identifier"][1]["value"]

    with pytest.raises(ValidationError) as exc:
        RadiotherapyTreatmentPlan(**data)

    errors = exc.value.errors()
    assert any("Identifier:displayName must have system" in e["msg"] for e in errors)
    assert any("Identifier:official must have value" in e["msg"] for e in errors)


# -----------------------------
# VALID PLAN
# -----------------------------
def test_valid_radiotherapy_treatment_plan():
    """Test that a fully valid radiotherapy treatment plan is accepted."""
    data = copy.deepcopy(BASE_PLAN)
    data["intent"] = "filler-order"  # Correct intent for CodeX RT

    # Should not raise any exception
    plan = RadiotherapyTreatmentPlan(**data)
    assert plan.intent == "filler-order"
    assert plan.status == "active"
