"""Tests for USCorePatient (formerly CustomPatient) constraints."""

import pytest
from datetime import date, timedelta
from pydantic import ValidationError
from rorepo.models.patient_model import USCorePatient


# -----------------------------
# IDENTIFIER
# -----------------------------
def test_missing_identifier():
    """Test validation fails when identifier is missing."""
    data = {
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("identifier" in str(e["loc"]) for e in errors)


def test_identifier_wrong_system():
    """Test validation fails when identifier system is incorrect."""
    data = {
        "identifier": [{"system": "http://wrong.system.org", "value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("identifier" in str(e["loc"]) for e in errors)


def test_identifier_missing_value():
    """Test validation fails when identifier value is missing."""
    data = {
        "identifier": [{"system": "http://hospital.org/mrn"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("identifier" in str(e["loc"]) for e in errors)


# -----------------------------
# NAME
# -----------------------------
def test_missing_name():
    """Test validation fails when name is missing."""
    data = {
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("name" in str(e["loc"]) for e in errors)


def test_missing_family_name():
    """Test validation fails when family name is missing."""
    data = {
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "name": [{"given": ["John"]}],  # family missing
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("family" in str(e["loc"]) for e in errors)


def test_missing_given_name():
    """Test validation fails when given name is missing."""
    data = {
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "name": [{"family": "Doe"}],  # given missing
        "birthDate": "1990-01-01",
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("given" in str(e["loc"]) for e in errors)


# -----------------------------
# BIRTHDATE
# -----------------------------
def test_missing_birthdate():
    """Test validation fails when birthdate is missing."""
    data = {
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("birthDate" in str(e["loc"]) for e in errors)


def test_birthdate_in_future():
    """Test validation fails when birthdate is in the future."""
    future_date = (date.today() + timedelta(days=10)).isoformat()

    data = {
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": future_date,
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("future" in e["msg"] for e in errors)


def test_birthdate_invalid_format():
    """Test validation fails when birthdate format is invalid."""
    data = {
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "01-01-1990",  # wrong format
        "gender": "male",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("expected YYYY-MM-DD" in e["msg"] for e in errors)


# -----------------------------
# GENDER
# -----------------------------
def test_missing_gender():
    """Test validation fails when gender is missing."""
    data = {
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("gender" in str(e["loc"]) for e in errors)


def test_invalid_gender():
    """Test validation fails when gender is invalid."""
    data = {
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "not-a-gender",  # invalid
    }

    with pytest.raises(ValidationError) as exc:
        USCorePatient(**data)

    errors = exc.value.errors()
    assert any("must be one of" in e["msg"] for e in errors)


# -----------------------------
# VALID PATIENT
# -----------------------------
def test_valid_patient():
    """Test that a fully valid USCorePatient passes validation."""
    data = {
        "resourceType": "Patient",
        "identifier": [{"system": "http://hospital.org/mrn", "value": "123"}],
        "name": [{"family": "Doe", "given": ["John"]}],
        "birthDate": "1990-01-01",
        "gender": "male",
    }
    patient = USCorePatient(**data)
    assert patient.gender == "male"
