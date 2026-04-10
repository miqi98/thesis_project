"""Piccolo configuration for the database."""

import os

from piccolo.conf.apps import AppRegistry
from piccolo.engine.sqlite import SQLiteEngine

# Define the project root directory (go up from src/rorepo/storage/ to project root)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

# Define the database directory and ensure it exists
DATABASE_DIR = os.path.join(PROJECT_ROOT, "database")
os.makedirs(DATABASE_DIR, exist_ok=True)

# Define the database path in the top-level database directory
DB_PATH = os.path.join(DATABASE_DIR, "rorepo.sqlite")

DB = SQLiteEngine(path=DB_PATH)

APP_REGISTRY = AppRegistry(
    apps=[
        "src.rorepo.storage.piccolo_app",
    ]
)

MIGRATION_MODULES = {
    "storage": "src.rorepo.storage.piccolo_migrations",
}
