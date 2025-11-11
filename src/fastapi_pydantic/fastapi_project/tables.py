"""Piccolo ORM table definitions for Patient and ServiceRequest resources.

Each table stores a FHIR-like resource with an ID and a JSON payload.
"""

from piccolo.table import Table
from piccolo.columns import Varchar, JSON


class PatientTable(Table):
    """Table for storing patient resources."""

    id = Varchar(primary_key=True)  # Unique patient identifier
    data = JSON()  # Full patient resource as JSON


class ServiceRequestTable(Table):
    """Table for storing service request resources."""

    id = Varchar(primary_key=True)  # Unique service request identifier
    data = JSON()  # Full service request resource as JSON
