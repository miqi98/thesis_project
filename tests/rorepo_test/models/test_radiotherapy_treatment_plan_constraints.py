"""Testing the contraints from codex using pytest."""

import pytest
from rorepo.models.radiotherapy_treatment_plan_model import RadiotherapyTreatmentPlan
from rorepo.helpers.fhir_utils import ValidationException


"""
Tests for radiotherapy treatment plan constraints.
"""


# -----------------------------
# META.PROFILE
# -----------------------------
def test_missing_codex_profile():
    """Test for the presence of META.profile."""
    data = {
        "resourceType": "ServiceRequest",
        "status": "active",
        "intent": "plan",
        "category": [
            {"coding": [{"system": "http://snomed.info/sct", "code": "1255724003", "display": "treatment plan"}]}
        ],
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

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentPlan(**data)

    issues = exc.value.issues
    assert any("meta.profile" in i.message for i in issues)


# -----------------------------
# INTENT
# -----------------------------
def test_invalid_intent_not_plan():
    """Test for the right intent."""
    data = {
        "resourceType": "ServiceRequest",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
            ]
        },
        "status": "active",
        "intent": "order",  # Invalid: should be 'plan'
        "category": [
            {"coding": [{"system": "http://snomed.info/sct", "code": "1255724003", "display": "treatment plan"}]}
        ],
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

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentPlan(**data)

    issues = exc.value.issues
    assert any("intent must be 'plan'" in i.message for i in issues)


# -----------------------------
# STATUS
# -----------------------------
def test_invalid_status():
    """Test for the status."""
    data = {
        "resourceType": "ServiceRequest",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
            ]
        },
        "status": "unknown",  # Invalid status
        "intent": "plan",
        "category": [
            {"coding": [{"system": "http://snomed.info/sct", "code": "1255724003", "display": "treatment plan"}]}
        ],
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

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentPlan(**data)

    issues = exc.value.issues
    assert any("status must be one of" in i.message for i in issues)


# -----------------------------
# CATEGORY
# -----------------------------
def test_missing_treatment_plan_category():
    """Test for the presence of the category."""
    data = {
        "resourceType": "ServiceRequest",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
            ]
        },
        "status": "active",
        "intent": "plan",
        "category": [
            {
                "coding": [
                    {
                        "code": "wrong-category"  # Missing SNOMED code
                    }
                ]
            }
        ],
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

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentPlan(**data)

    issues = exc.value.issues
    assert any("category must include SNOMED" in i.message for i in issues)


# -----------------------------
# MODALITY EXTENSION
# -----------------------------
def test_missing_modality_extension():
    """Test for the presence of the modality."""
    data = {
        "resourceType": "ServiceRequest",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
            ]
        },
        "status": "active",
        "intent": "plan",
        "category": [
            {"coding": [{"system": "http://snomed.info/sct", "code": "1255724003", "display": "treatment plan"}]}
        ],
        "code": {
            "concept": {
                "coding": [
                    {"system": "http://snomed.info/sct", "code": "1255724003", "display": "Radiotherapy treatment plan"}
                ]
            }
        },
        "subject": {"reference": "Patient/example-patient-001"},
        "basedOn": [{"reference": "ServiceRequest/course-prescription-001"}],
        # Missing modality extension
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentPlan(**data)

    issues = exc.value.issues
    assert any("modality extension is required" in i.message for i in issues)


# -----------------------------
# BASEDON
# -----------------------------
def test_missing_basedon():
    """Test on basedon presence."""
    data = {
        "resourceType": "ServiceRequest",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
            ]
        },
        "extension": [
            {
                "url": "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-modality",
                "valueCodeableConcept": {
                    "coding": [
                        {
                            "system": "http://snomed.info/sct",
                            "code": "1156506007",
                            "display": "External beam radiation therapy using photons",
                        }
                    ]
                },
            }
        ],
        "status": "active",
        "intent": "plan",
        "category": [
            {"coding": [{"system": "http://snomed.info/sct", "code": "1255724003", "display": "treatment plan"}]}
        ],
        "code": {
            "concept": {
                "coding": [
                    {"system": "http://snomed.info/sct", "code": "1255724003", "display": "Radiotherapy treatment plan"}
                ]
            }
        },
        "subject": {"reference": "Patient/example-patient-001"},
        # Missing basedOn
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentPlan(**data)

    issues = exc.value.issues
    assert any("basedOn must reference" in i.message for i in issues)


def test_basedon_wrong_reference_type():
    """Test on rightfulness of the basedon."""
    data = {
        "resourceType": "ServiceRequest",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
            ]
        },
        "extension": [
            {
                "url": "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-modality",
                "valueCodeableConcept": {
                    "coding": [
                        {
                            "system": "http://snomed.info/sct",
                            "code": "1156506007",
                            "display": "External beam radiation therapy using photons",
                        }
                    ]
                },
            }
        ],
        "status": "active",
        "intent": "plan",
        "category": [
            {"coding": [{"system": "http://snomed.info/sct", "code": "1255724003", "display": "treatment plan"}]}
        ],
        "code": {
            "concept": {
                "coding": [
                    {"system": "http://snomed.info/sct", "code": "1255724003", "display": "Radiotherapy treatment plan"}
                ]
            }
        },
        "subject": {"reference": "Patient/example-patient-001"},
        "basedOn": [
            {
                "reference": "Patient/wrong-reference"  # Wrong type
            }
        ],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentPlan(**data)

    issues = exc.value.issues
    assert any("basedOn must reference" in i.message for i in issues)


# -----------------------------
# REPLACES
# -----------------------------
def test_replaces_wrong_reference_type():
    """Test for the reference."""
    data = {
        "resourceType": "ServiceRequest",
        "meta": {
            "profile": [
                "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-radiotherapy-treatment-plan"
            ]
        },
        "extension": [
            {
                "url": "http://hl7.org/fhir/us/codex-radiation-therapy/StructureDefinition/codexrt-modality",
                "valueCodeableConcept": {
                    "coding": [
                        {
                            "system": "http://snomed.info/sct",
                            "code": "1156506007",
                            "display": "External beam radiation therapy using photons",
                        }
                    ]
                },
            }
        ],
        "status": "active",
        "intent": "plan",
        "category": [
            {"coding": [{"system": "http://snomed.info/sct", "code": "1255724003", "display": "treatment plan"}]}
        ],
        "code": {
            "concept": {
                "coding": [
                    {"system": "http://snomed.info/sct", "code": "1255724003", "display": "Radiotherapy treatment plan"}
                ]
            }
        },
        "subject": {"reference": "Patient/example-patient-001"},
        "basedOn": [{"reference": "ServiceRequest/course-prescription-001"}],
        "replaces": [
            {
                "reference": "Patient/wrong-reference"  # Wrong type
            }
        ],
    }

    with pytest.raises(ValidationException) as exc:
        RadiotherapyTreatmentPlan(**data)

    issues = exc.value.issues
    assert any("replaces must reference" in i.message for i in issues)
