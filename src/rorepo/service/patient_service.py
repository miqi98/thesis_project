"""Service layer for patient-related business logic operations."""

import uuid
from src.rorepo.models.patient_model import CustomPatient
from src.rorepo.storage import patient_store


class PatientService:
    """Service class for handling patient operations."""

    @staticmethod
    async def create_patient(resource: CustomPatient):
        """Create a new patient with a generated UUID."""
        id_ = str(uuid.uuid4())  # business logic
        return await patient_store.save_patient(id_, resource)

    @staticmethod
    async def update_patient(id_: str, resource: CustomPatient):
        """Update an existing patient by ID."""
        return await patient_store.update_patient(id_, resource)

    @staticmethod
    async def delete_patient(id_: str):
        """Delete a patient by ID."""
        return await patient_store.delete_patient(id_)

    @staticmethod
    async def read_patient(id_: str):
        """Read a patient by ID."""
        return await patient_store.read_patient(id_)
