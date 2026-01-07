"""Piccolo app configuration for storage."""

from piccolo.conf.apps import AppConfig
from src.rorepo.storage.tables import PatientTable, ServiceRequestTable

APP_CONFIG = AppConfig(
    app_name="core",
    migrations_folder_path="src/rorepo/core/piccolo_migrations",
    table_classes=[PatientTable, ServiceRequestTable],
    migration_dependencies=[],
    commands=[],
)
