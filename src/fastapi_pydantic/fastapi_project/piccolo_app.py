"""Piccolo application configuration for the FastAPI project.

This file defines the AppConfig used by Piccolo to locate migrations
and discover ORM table classes.
"""

import os
from piccolo.conf.apps import AppConfig, table_finder, get_package

# Resolve the current directory path of this file
CURRENT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))

# Define the Piccolo application configuration
APP_CONFIG = AppConfig(
    app_name="fastapi_project",  # Name of the Piccolo app
    migrations_folder_path=os.path.join(CURRENT_DIRECTORY, "piccolo_migrations"),  # Path to store migration files
    table_classes=table_finder(
        modules=[".tables"],
        package=get_package(__name__),
        exclude_imported=True,
    ),  # Automatically discover table classes in tables.py
    migration_dependencies=[],  # No migration dependencies
    commands=[],  # No custom commands
)
