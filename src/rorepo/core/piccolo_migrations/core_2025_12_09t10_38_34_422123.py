"""Migration to drop columns from ServiceRequestTable."""

from piccolo.apps.migrations.auto.migration_manager import MigrationManager


ID = "2025-12-09T10:38:34:422123"
VERSION = "1.30.0"
DESCRIPTION = ""


async def forwards():
    """Apply the migration to drop columns."""
    manager = MigrationManager(
        migration_id=ID, app_name="core", description=DESCRIPTION
    )

    manager.drop_column(
        table_class_name="ServiceRequestTable",
        tablename="service_request_table",
        column_name="end",
        db_column_name="end",
        schema=None,
    )

    manager.drop_column(
        table_class_name="ServiceRequestTable",
        tablename="service_request_table",
        column_name="patient_ref",
        db_column_name="patient_ref",
        schema=None,
    )

    manager.drop_column(
        table_class_name="ServiceRequestTable",
        tablename="service_request_table",
        column_name="start",
        db_column_name="start",
        schema=None,
    )

    return manager
