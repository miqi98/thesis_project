"""Patient service layer for CRUD operations."""

import uuid
from src.rorepo.models.patient_model import CustomPatient
from src.rorepo.storage import patient_store
from src.rorepo.helpers.fhir_utils import ValidationException
from pydantic import ValidationError


"""async def create_patient(resource: dict):
    #Create a new Patient.
    try:
        patient = CustomPatient.parse_obj(resource)
    except ValidationError as e:
        return fhir_utils.handle_validation_error(e)
    id_ = str(uuid.uuid4())
    return await patient_store.save_patient(id_, patient)"""


def validator_patient(resource: dict):
    """Check first if the dict can be parse into a correct CustomPatient."""
    try:
        return CustomPatient.parse_obj(resource)
    except ValidationError as e:
        raise ValidationException(e)


async def create_patient(resource: dict):
    """Create now the patient with the correct dict so that this function always return  a CustomPatient."""
    patient = validator_patient(resource)
    id_ = str(uuid.uuid4())
    patient = await patient_store.save_patient(id_, patient)
    patient.id = id_
    return patient


async def update_patient(id_: str, resource: CustomPatient):
    """Update an existing Patient."""
    patient = await patient_store.update_patient(id_, resource)
    return patient


async def delete_patient(id_: str):
    """Delete a Patient by ID."""
    return await patient_store.delete_patient(id_)


async def read_patient(id_: str):
    """Read a Patient by ID."""
    patient = await patient_store.read_patient(id_)
    return patient
