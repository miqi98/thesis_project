"""Defines database tables for FHIR resources using Piccolo ORM."""

from piccolo.table import Table
from piccolo.columns import Varchar, JSON


class PatientTable(Table):
    """Stores Patient resources with FHIR-compliant structure."""

    id = Varchar(length=50, primary_key=True)  # FHIR resource ID
    # did fixed the maximum length of the id to 50
    data = JSON()  # Full Patient resource as JSON


class ServiceRequestTable(Table):
    """Stores ServiceRequests resources with FHIR-compliant structure."""

    id = Varchar(length=50, primary_key=True)  # FHIR resource ID
    data = JSON()  # Full ServiceRequest resource as JSON
