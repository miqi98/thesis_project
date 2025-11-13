"""Global Piccolo configuration file.

This file defines the database engine and registers the Piccolo app
so that migrations and ORM tables are properly discovered.
"""

# -------------------- Imports --------------------
from piccolo.conf.apps import AppRegistry
from piccolo.engine.sqlite import SQLiteEngine


# -------------------- Database Engine --------------------
# Configure the SQLite database engine.
# The database file will be created at the project root with the given name.
DB = SQLiteEngine(path="dbfhir.sql")


# -------------------- App Registry --------------------
# Register the Piccolo app so migrations and tables are discovered.
# Each entry in `apps` points to the piccolo_app.py file of a Piccolo app.
APP_REGISTRY = AppRegistry(
    apps=[
        "fastapi_project.piccolo_app",  # Path to the Piccolo app config
    ]
)
