import pytest
from datetime import date, timedelta
from rorepo.models.patient_model import CustomPatient
from rorepo.helpers.fhir_utils import ValidationException


# -----------------------------
# IDENTIFIER
# -----------------------------
def test_missing_identifier():
    data = {
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any(i.location == ["identifier"] for i in issues)


# -----------------------------
# NAME
# -----------------------------
def test_missing_name():
    data = {
        "identifier": [{"value": "123"}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any(i.location == ["name"] for i in issues)


def test_missing_family_name():
    data = {
        "identifier": [{"value": "123"}],
        "name": [{"given": ["John"]}],  # family missing
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any(i.location == ["name", "family"] for i in issues)


def test_missing_given_name():
    data = {
        "identifier": [{"value": "123"}],
        "name": [{"family": "Doe"}],  # given missing
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any(i.location == ["name", "given"] for i in issues)


# -----------------------------
# BIRTHDATE
# -----------------------------
def test_missing_birthdate():
    data = {
        "identifier": [{"value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "gender": "male",
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any(i.location == ["birthDate"] for i in issues)


def test_birthdate_in_future():
    future_date = (date.today() + timedelta(days=10)).isoformat()

    data = {
        "identifier": [{"value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": future_date,
        "gender": "male",
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any("future" in i.message for i in issues)


def test_birthdate_invalid_format():
    data = {
        "identifier": [{"value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "01-01-1990",  # wrong format
        "gender": "male",
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any("expected YYYY-MM-DD" in i.message for i in issues)


# -----------------------------
# GENDER
# -----------------------------
def test_missing_gender():
    data = {
        "identifier": [{"value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any(i.location == ["gender"] for i in issues)


def test_invalid_gender():
    data = {
        "identifier": [{"value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "other",  # invalid
    }

    with pytest.raises(ValidationException) as exc:
        CustomPatient(**data)

    issues = exc.value.issues
    assert any("must be one of" in i.message for i in issues)
