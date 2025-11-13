"""Piccolo app configuration for the fhir_resources_project.

This file registers all ORM tables and sets up migration paths
so Piccolo can manage schema changes for FHIR resources.
"""

# -------------------- Imports --------------------
import os

from piccolo.conf.apps import AppConfig, table_finder, get_package


# -------------------- Current Directory --------------------
# Resolve the absolute path of the current file's directory.
CURRENT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))


# -------------------- App Configuration --------------------
APP_CONFIG = AppConfig(
    # Name of the Piccolo app
    app_name="fhir_resources_project",
    # Folder where migration files will be stored
    migrations_folder_path=os.path.join(CURRENT_DIRECTORY, "piccolo_migrations"),
    # Automatically discover and register all Table subclasses in tables.py
    table_classes=table_finder(
        modules=[".tables"],
        package=get_package(__name__),
        exclude_imported=True,
    ),
    # Dependencies on other Piccolo apps (none in this case)
    migration_dependencies=[],
    # Custom commands for this app (none defined here)
    commands=[],
)
