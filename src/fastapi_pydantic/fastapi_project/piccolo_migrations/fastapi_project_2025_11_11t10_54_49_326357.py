"""Piccolo migration script for creating PatientTable and ServiceRequestTable.

This migration adds two tables with `id` and `data` columns to store
FHIR-like resources in JSON format.
"""

from piccolo.apps.migrations.auto.migration_manager import MigrationManager
from piccolo.columns.column_types import JSON, Varchar
from piccolo.columns.indexes import IndexMethod

# Migration metadata
ID = "2025-11-11T10:54:49:326357"
VERSION = "1.30.0"
DESCRIPTION = ""


async def forwards():
    """Apply the migration by creating tables and columns."""
    manager = MigrationManager(migration_id=ID, app_name="fastapi_project", description=DESCRIPTION)

    # Create PatientTable
    manager.add_table(
        class_name="PatientTable",
        tablename="patient_table",
        schema=None,
        columns=None,
    )

    # Create ServiceRequestTable
    manager.add_table(
        class_name="ServiceRequestTable",
        tablename="service_request_table",
        schema=None,
        columns=None,
    )

    # Add id column to PatientTable
    manager.add_column(
        table_class_name="PatientTable",
        tablename="patient_table",
        column_name="id",
        db_column_name="id",
        column_class_name="Varchar",
        column_class=Varchar,
        params={
            "length": 255,
            "default": "",
            "null": False,
            "primary_key": True,
            "unique": False,
            "index": False,
            "index_method": IndexMethod.btree,
            "choices": None,
            "db_column_name": None,
            "secret": False,
        },
        schema=None,
    )

    # Add data column to PatientTable
    manager.add_column(
        table_class_name="PatientTable",
        tablename="patient_table",
        column_name="data",
        db_column_name="data",
        column_class_name="JSON",
        column_class=JSON,
        params={
            "default": "{}",
            "null": False,
            "primary_key": False,
            "unique": False,
            "index": False,
            "index_method": IndexMethod.btree,
            "choices": None,
            "db_column_name": None,
            "secret": False,
        },
        schema=None,
    )

    # Add id column to ServiceRequestTable
    manager.add_column(
        table_class_name="ServiceRequestTable",
        tablename="service_request_table",
        column_name="id",
        db_column_name="id",
        column_class_name="Varchar",
        column_class=Varchar,
        params={
            "length": 255,
            "default": "",
            "null": False,
            "primary_key": True,
            "unique": False,
            "index": False,
            "index_method": IndexMethod.btree,
            "choices": None,
            "db_column_name": None,
            "secret": False,
        },
        schema=None,
    )

    # Add data column to ServiceRequestTable
    manager.add_column(
        table_class_name="ServiceRequestTable",
        tablename="service_request_table",
        column_name="data",
        db_column_name="data",
        column_class_name="JSON",
        column_class=JSON,
        params={
            "default": "{}",
            "null": False,
            "primary_key": False,
            "unique": False,
            "index": False,
            "index_method": IndexMethod.btree,
            "choices": None,
            "db_column_name": None,
            "secret": False,
        },
        schema=None,
    )

    return manager
