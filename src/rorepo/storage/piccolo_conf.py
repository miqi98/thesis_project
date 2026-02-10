"""Piccolo configuration for the database."""

from piccolo.conf.apps import AppRegistry
from piccolo.engine.sqlite import SQLiteEngine

DB = SQLiteEngine(path="src/rorepo/database/rorepo.sqlite")

APP_REGISTRY = AppRegistry(
    apps=[
        "src.rorepo.storage.piccolo_app",
    ]
)

# Set migration path to storage folder
MIGRATION_MODULES = {
    "storage": "src.rorepo.storage.migrations",
}
