import asyncio
from src.rorepo.storage.tables import AppointmentTable

async def create_table():
    await AppointmentTable.create_table()

if __name__ == "__main__":
    asyncio.run(create_table())
