"""Piccolo app configuration for storage."""

import os

from piccolo.conf.apps import AppConfig
from rorepo.storage.tables import (
    PatientTable,
    ServiceRequestTable,
    AppointmentTable,
    RadiotherapyTreatmentSessionTable,
    RadiotherapyTreatedPlanTable,
    RadiotherapyTreatmentPlanTable,
)

# Get the absolute path to the storage directory
STORAGE_DIR = os.path.dirname(os.path.abspath(__file__))

APP_CONFIG = AppConfig(
    app_name="storage",
    migrations_folder_path=os.path.join(STORAGE_DIR, "piccolo_migrations"),
    table_classes=[
        PatientTable,
        ServiceRequestTable,
        AppointmentTable,
        RadiotherapyTreatmentSessionTable,
        RadiotherapyTreatedPlanTable,
        RadiotherapyTreatmentPlanTable,
    ],
    migration_dependencies=[],
    commands=[],
)
