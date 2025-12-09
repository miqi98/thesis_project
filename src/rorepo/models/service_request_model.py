from fhir.resources.servicerequest import ServiceRequest
from pydantic import root_validator

class CustomServiceRequest(ServiceRequest):
    """
    Custom ServiceRequest model that enforces IHE Radiology (IHE-RO) constraints
    on top of the FHIR core specification.
    """

    @root_validator
    def check_constraints(cls, values):
        # 1. Intent must be 'order'
        if values.get("intent") != "order":
            raise ValueError("IHE-RO constraint: ServiceRequest.intent must be 'order'")

        # 2. Subject must reference a Patient
        subject = values.get("subject")
        if subject is None or subject.resource_type != "Patient":
            raise ValueError("IHE-RO constraint: ServiceRequest.subject must reference a Patient")

        # 3. Code must be present (procedure code)
        if not values.get("code"):
            raise ValueError("IHE-RO constraint: ServiceRequest.code is required")

        # 4. Identifier must include accession number
        identifiers = values.get("identifier", [])
        accession_present = any(
            id_.type and id_.type.coding and any(c.code == "ACSN" for c in id_.type.coding)
            for id_ in identifiers
        )
        if not accession_present:
            raise ValueError("IHE-RO constraint: ServiceRequest.identifier must include accession number (ACSN)")

        return values
