"""Defines Piccolo ORM tables for FHIR resources."""

from piccolo.table import Table
from piccolo.columns import Varchar, JSON


class ServiceRequestTable(Table):
    """Stores ServiceRequests resources with FHIR-compliant structure."""

    id = Varchar(length=50, primary_key=True)  # FHIR resource ID
    data = JSON()  # Full ServiceRequest resource as JSON
