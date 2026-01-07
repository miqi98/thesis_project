"""Script to create the Appointment table in the database."""

import asyncio
from src.rorepo.storage.tables import AppointmentTable


async def create_table():
    """Create the AppointmentTable in the database."""
    await AppointmentTable.create_table()


if __name__ == "__main__":
    asyncio.run(create_table())
