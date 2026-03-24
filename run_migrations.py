#!/usr/bin/env python
"""Script to run Piccolo migrations."""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

# Set the PICCOLO_CONF environment variable to point to our config module
os.environ["PICCOLO_CONF"] = "rorepo.storage.piccolo_conf"

# Import asyncio for running async functions
import asyncio

# Import the new and forwards functions from piccolo modules
from piccolo.apps.migrations.commands.new import new as create_migration
from piccolo.apps.migrations.commands.forwards import forwards as apply_migrations


def main():
    """Run the database migrations."""
    print("\n=== Creating Migration ===")

    try:
        # Run the async function using asyncio.run()
        # Use auto=True and provide empty desc since we just want schema changes detected automatically
        asyncio.run(
            create_migration(
                app_name="storage",
                auto=True,
                desc="auto-migration",
            )
        )

        # Check if any changes were made (result will be None or contain info)
        print("Migration created/checked!")

    except Exception as e:
        print(f"Note during migration check: {e}")

    print("\n=== Applying Migrations ===")

    try:
        # Run all pending migrations
        # Use fake=True if tables already exist but you want migration marked as complete
        asyncio.run(apply_migrations(app_name="storage", migration_id="all", fake=False))

    except Exception as e:
        # If error about table existing, suggest using --fake next time
        if "already exists" in str(e):
            print(f"Migration note: {e}")
            print("Hint: If tables already exist in DB but aren't tracked by Piccolo,")
            print("      you may need to use fake=True or manually manage migration state.")
        else:
            raise


if __name__ == "__main__":
    main()
