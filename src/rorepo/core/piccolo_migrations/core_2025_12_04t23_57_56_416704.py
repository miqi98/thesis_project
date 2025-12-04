"""Migration file for database schema changes."""

from piccolo.apps.migrations.auto.migration_manager import MigrationManager


ID = "2025-12-04T23:57:56:416704"
VERSION = "1.30.0"
DESCRIPTION = ""


async def forwards():
    """Execute the forward migration."""
    manager = MigrationManager(
        migration_id=ID, app_name="", description=DESCRIPTION
    )

    def run():
        print(f"running {ID}")

    manager.add_raw(run)

    return manager
