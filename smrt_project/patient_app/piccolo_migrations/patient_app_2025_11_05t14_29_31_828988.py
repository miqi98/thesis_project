"""Defines Piccolo ORM tables for FHIR Patient and ServiceRequest resources."""

from piccolo.apps.migrations.auto.migration_manager import MigrationManager


ID = "2025-11-05T14:29:31:828988"
VERSION = "1.30.0"
DESCRIPTION = ""


"""Apply migration changes to the database schema."""


async def forwards():
    """Register a migration step that logs the migration ID during execution."""
    manager = MigrationManager(migration_id=ID, app_name="", description=DESCRIPTION)

    def run():
        print(f"running {ID}")

    manager.add_raw(run)

    return manager
