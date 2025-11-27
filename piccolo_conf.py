"""Piccolo configuration for the database."""

from piccolo.conf.apps import AppRegistry
from piccolo.engine.sqlite import SQLiteEngine

DB = SQLiteEngine(path="dbfhir.sql")

APP_REGISTRY = AppRegistry(
    apps=[
        "src.rorepo.storage.piccolo_app",
    ]
)

