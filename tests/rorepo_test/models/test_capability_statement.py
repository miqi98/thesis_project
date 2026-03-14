"""Tests for the capability statement functionality."""

from datetime import datetime
from fhir.resources.capabilitystatement import CapabilityStatement
from rorepo.helpers.cap_statement import build_capability_statement


def test_capability_statement_is_valid_fhir_resource():
    """Test that the capability statement is a valid FHIR CapabilityStatement resource."""
    cap_statement = build_capability_statement()

    # Should be a CapabilityStatement instance
    assert isinstance(cap_statement, CapabilityStatement)

    # Should have __resource_type__
    assert cap_statement.__resource_type__ == "CapabilityStatement"


def test_capability_statement_has_required_fields():
    """Test that the capability statement has all required fields."""
    cap_statement = build_capability_statement()

    # Required fields according to FHIR spec
    assert cap_statement.status is not None
    assert cap_statement.date is not None
    assert cap_statement.kind is not None
    assert cap_statement.fhirVersion is not None
    assert cap_statement.format is not None


def test_capability_statement_status_is_active():
    """Test that the capability statement status is 'active'."""
    cap_statement = build_capability_statement()
    assert cap_statement.status == "active"


def test_capability_statement_kind_is_instance():
    """Test that the capability statement kind is 'instance'."""
    cap_statement = build_capability_statement()
    assert cap_statement.kind == "instance"


def test_capability_statement_fhir_version():
    """Test that the capability statement specifies FHIR version."""
    cap_statement = build_capability_statement()
    assert cap_statement.fhirVersion == "5"


def test_capability_statement_supports_json_format():
    """Test that the capability statement supports JSON format."""
    cap_statement = build_capability_statement()
    assert "json" in cap_statement.format


def test_capability_statement_has_date():
    """Test that the capability statement has a valid date."""
    cap_statement = build_capability_statement()

    # Should have a date
    assert cap_statement.date is not None

    # Date should be a datetime object or string
    assert isinstance(cap_statement.date, (str, datetime))

    # If it's a datetime, it should be valid
    if isinstance(cap_statement.date, datetime):
        assert cap_statement.date.tzinfo is not None, "Date should have timezone info"


def test_capability_statement_has_rest_definition():
    """Test that the capability statement has REST definition."""
    cap_statement = build_capability_statement()

    # Should have rest array
    assert cap_statement.rest is not None
    assert len(cap_statement.rest) > 0

    # First rest element should be server mode
    assert cap_statement.rest[0].mode == "server"


def test_capability_statement_supports_patient_resource():
    """Test that the capability statement supports Patient resource."""
    cap_statement = build_capability_statement()

    # Get resources from rest definition
    resources = cap_statement.rest[0].resource
    assert resources is not None

    # Find Patient resource
    patient_resource = next((r for r in resources if r.type == "Patient"), None)
    assert patient_resource is not None, "Patient resource not found in capability statement"


def test_capability_statement_patient_interactions():
    """Test that Patient resource has correct interactions."""
    cap_statement = build_capability_statement()

    # Get Patient resource
    resources = cap_statement.rest[0].resource
    patient_resource = next((r for r in resources if r.type == "Patient"), None)

    # Check interactions
    assert patient_resource.interaction is not None
    interaction_codes = [i.code for i in patient_resource.interaction]

    # Should support read, search-type, and create
    assert "read" in interaction_codes
    assert "search-type" in interaction_codes
    assert "create" in interaction_codes


def test_capability_statement_serialization():
    """Test that the capability statement can be serialized to dict."""
    cap_statement = build_capability_statement()

    # Should be able to convert to dict
    cap_dict = cap_statement.model_dump()

    assert isinstance(cap_dict, dict)
    assert cap_dict["resourceType"] == "CapabilityStatement"
    assert cap_dict["status"] == "active"
    assert cap_dict["kind"] == "instance"


def test_capability_statement_json_serialization():
    """Test that the capability statement can be serialized to JSON."""
    cap_statement = build_capability_statement()

    # Should be able to convert to JSON string
    cap_json = cap_statement.model_dump_json()

    assert isinstance(cap_json, str)
    assert "CapabilityStatement" in cap_json
    assert "active" in cap_json


def test_capability_statement_rest_resource_count():
    """Test the number of resources defined in the capability statement."""
    cap_statement = build_capability_statement()

    resources = cap_statement.rest[0].resource

    # Currently only Patient is defined
    assert len(resources) == 1
    assert resources[0].type == "Patient"


def test_capability_statement_immutability():
    """Test that multiple calls return consistent capability statements."""
    cap_statement_1 = build_capability_statement()
    cap_statement_2 = build_capability_statement()

    # Core properties should be the same
    assert cap_statement_1.status == cap_statement_2.status
    assert cap_statement_1.kind == cap_statement_2.kind
    assert cap_statement_1.fhirVersion == cap_statement_2.fhirVersion
    assert cap_statement_1.format == cap_statement_2.format

    # REST definitions should be the same
    assert len(cap_statement_1.rest) == len(cap_statement_2.rest)
    assert cap_statement_1.rest[0].mode == cap_statement_2.rest[0].mode
