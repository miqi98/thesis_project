"""Creating the function for the capability statement."""

from datetime import datetime, timezone
from fhir.resources.capabilitystatement import CapabilityStatement


def build_capability_statement():
    """Capability statement."""
    return CapabilityStatement(
        status="active",
        date=datetime.now(timezone.utc).isoformat(),
        kind="instance",
        fhirVersion="5",  # should work for R4 too
        format=["json"],
        rest=[
            {
                "mode": "server",
                "resource": [
                    {
                        "type": "Patient",
                        "interaction": [
                            {"code": "read"},
                            {"code": "search-type"},
                            {"code": "create"},
                        ],
                    }
                ],
            }
        ],
    )
