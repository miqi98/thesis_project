"""Piccolo configuration for the FastAPI project.

This file defines the database engine and registers the Piccolo app.
"""

from piccolo.conf.apps import AppRegistry
from piccolo.engine.sqlite import SQLiteEngine

# Configure the SQLite database engine
DB = SQLiteEngine(path="dbfastapi.sql")

# Register the Piccolo app so migrations and tables are discovered
APP_REGISTRY = AppRegistry(
    apps=[
        "fastapi_project.piccolo_app",  # Path to the Piccolo app config
    ]
)
