"""Piccolo ORM table definitions for FHIR resources.

This module defines database tables for Patient and ServiceRequest resources,
storing the full FHIR-compliant JSON payloads.
"""

# -------------------- Imports --------------------
from piccolo.table import Table
from piccolo.columns import Varchar, JSON


# -------------------- Patient Table --------------------


class PatientTable(Table):
    """ORM table for Patient resources.

    - `id`: Primary key, corresponds to the FHIR resource ID.
    - `data`: JSON column storing the full Patient resource payload.
    """

    id = Varchar(primary_key=True)
    data = JSON()  # Store full FHIR Patient resource as JSON


# -------------------- ServiceRequest Table --------------------


class ServiceRequestTable(Table):
    """ORM table for ServiceRequest resources.

    - `id`: Primary key, corresponds to the FHIR resource ID.
    - `data`: JSON column storing the full ServiceRequest resource payload.
    """

    id = Varchar(primary_key=True)
    data = JSON()  # Store full FHIR ServiceRequest resource as JSON
