"""Piccolo configuration for the project."""

from piccolo.conf.apps import AppRegistry
from piccolo.engine.sqlite import SQLiteEngine

# Is to define the database engine and  configuration for piccolo orm to sqlite
# for now we go with that because
# but there also postgreSQL or mysql
DB = SQLiteEngine(path="C:/Users/aziab/smrtup/src/fhirStarter/db.sqlite")

APP_REGISTRY = AppRegistry(
    # to resgiqter module containing tables definition
    apps=[
        "smrt_project.piccolo_app",
        # imports the tables from smrt_project/tables.py
    ]
)
