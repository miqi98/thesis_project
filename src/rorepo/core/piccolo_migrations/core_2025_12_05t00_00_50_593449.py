"""Migration file for database schema changes."""

from piccolo.apps.migrations.auto.migration_manager import MigrationManager


ID = "2025-12-05T00:00:50:593449"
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
