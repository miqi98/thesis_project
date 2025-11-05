"""Defines database tables for FHIR resources using Piccolo ORM."""

from piccolo.table import Table
from piccolo.columns import Varchar, JSON


class PatientTable(Table):
    """Stores Patient resources with FHIR-compliant structure."""

    id = Varchar(length=50, primary_key=True)  # FHIR resource ID
    data = JSON()  # Full Patient resource as JSON
