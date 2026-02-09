"""Piccolo app configuration for storage."""

from piccolo.conf.apps import AppConfig
from rorepo.storage.tables import PatientTable, ServiceRequestTable, AppointmentTable, RadiotherapyTreatmentSessionTable

APP_CONFIG = AppConfig(
    app_name="storage",
    migrations_folder_path="piccolo_migrations",
    table_classes=[PatientTable, ServiceRequestTable, AppointmentTable, RadiotherapyTreatmentSessionTable],
    migration_dependencies=[],
    commands=[],
)
