# src/rorepo/storage/tables.py
from piccolo.table import Table
from piccolo.columns import Varchar, JSON, UUID
from src.rorepo.storage.piccolo_app import DB


class PatientTable(Table, db=DB):
    """Stores Patient resources with FHIR-compliant structure."""
    id = UUID(primary_key=True)  # FHIR resource ID
    # Optional: indexed fields for queries
    family_name = Varchar(length=100, index=True, null=True)
    given_name = Varchar(length=100, index=True, null=True)
    birth_date = Varchar(length=20, index=True, null=True)

    data = JSON()  # Full Patient resource as JSON


class ServiceRequestTable(Table, db=DB):
    """Stores ServiceRequest resources with FHIR-compliant structure."""
    id = UUID(primary_key=True)  # FHIR resource ID
    code = Varchar(length=100, index=True, null=True)  # optional searchable field
    status = Varchar(length=50, index=True, null=True)  # optional searchable field

    data = JSON()  # Full ServiceRequest resource as JSON
