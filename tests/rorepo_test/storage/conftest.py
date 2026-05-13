"""Shared test fixtures for storage layer testing."""

import asyncio
import os
import sys
import pytest
import tempfile
from pathlib import Path

# Add src to path so piccolo modules can be found
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

# Set PICCOLO_CONF environment variable for Piccolo to find configuration
os.environ["PICCOLO_CONF"] = "rorepo.storage.piccolo_conf"

from piccolo.engine.sqlite import SQLiteEngine
from piccolo.table import create_db_tables, drop_db_tables
from rorepo.storage.tables import (
    PatientTable,
    ServiceRequestTable,
    AppointmentTable,
    RadiotherapyTreatmentSessionTable,
    RadiotherapyTreatedPlanTable,
    RadiotherapyTreatmentPlanTable,
)


# Create a temporary test database file (persists across asyncio.run() calls)
TEST_DB_PATH = os.path.join(tempfile.gettempdir(), "smrtup_test.db")

# Create SQLite database with the test database file
TEST_DB = SQLiteEngine(path=TEST_DB_PATH)

# Override the database for all tables
for table in [
    PatientTable,
    ServiceRequestTable,
    AppointmentTable,
    RadiotherapyTreatmentSessionTable,
    RadiotherapyTreatedPlanTable,
    RadiotherapyTreatmentPlanTable,
]:
    table._meta.db = TEST_DB


async def async_setup_tables():
    """Create all test tables."""
    tables = [
        PatientTable,
        ServiceRequestTable,
        AppointmentTable,
        RadiotherapyTreatmentSessionTable,
        RadiotherapyTreatedPlanTable,
        RadiotherapyTreatmentPlanTable,
    ]
    await create_db_tables(*tables, if_not_exists=True)


async def async_drop_tables():
    """Drop all test tables."""
    tables = [
        PatientTable,
        ServiceRequestTable,
        AppointmentTable,
        RadiotherapyTreatmentSessionTable,
        RadiotherapyTreatedPlanTable,
        RadiotherapyTreatmentPlanTable,
    ]
    await drop_db_tables(*tables)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Session-level setup: create test database tables once."""
    try:
        # Create tables
        asyncio.run(async_setup_tables())
        yield
        # Cleanup
        asyncio.run(async_drop_tables())
    except Exception as e:
        print(f"Database setup error: {e}")
        yield


@pytest.fixture(autouse=True)
def cleanup_tables():
    """Function-level cleanup: truncate all tables after each test."""
    yield
    # Cleanup data after each test (but keep tables)
    try:
        asyncio.run(cleanup_all_tables())
    except Exception:
        pass


async def cleanup_all_tables():
    """Delete all rows from each table."""
    tables = [
        PatientTable,
        ServiceRequestTable,
        AppointmentTable,
        RadiotherapyTreatmentSessionTable,
        RadiotherapyTreatedPlanTable,
        RadiotherapyTreatmentPlanTable,
    ]
    for table in tables:
        try:
            await table.delete().run()
        except Exception:
            pass


@pytest.fixture
def setup_test_db():
    """Fixture for tests that need database setup."""
    yield
