"""Test module for Piccolo ORM checks."""

import asyncio
from piccolo.engine.sqlite import SQLiteEngine
from piccolo.querystring import QueryString


async def check_tables():
    """Check and print tables in the SQLite database."""
    engine = SQLiteEngine(path="db.sqlite")

    # Build a QueryString object instead of passing a raw string
    query = QueryString("SELECT name FROM sqlite_master WHERE type='table';")
    results = await engine.run_querystring(query)

    print("Tables in DB:", results)


asyncio.run(check_tables())
