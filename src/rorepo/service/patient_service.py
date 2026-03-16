"""Patient service layer for CRUD operations."""

import json
import uuid
from pydantic import ValidationError
from rorepo.models.patient_model import USCorePatient
from rorepo.helpers.fhir_utils import Issue, raise_validation_error
from rorepo.storage import patient_store
from rorepo.storage.tables import PatientTable


async def _ensure_mrn_uniqueness(resource: USCorePatient):
    """Ensure the patient's MRN is unique in the database."""
    mrn_value = None
    if resource.identifier:
        for ident in resource.identifier:
            if getattr(ident, "system", None) == "http://hospital.org/mrn":
                mrn_value = getattr(ident, "value", None)
                break

    if mrn_value:
        try:
            all_patients = await PatientTable.select()
            for p in all_patients:
                p_data = json.loads(p["data"])
                for p_ident in p_data.get("identifier", []):
                    if p_ident.get("system") == "http://hospital.org/mrn" and p_ident.get("value") == mrn_value:
                        raise_validation_error(
                            [
                                Issue(
                                    message=f"Patient with MRN '{mrn_value}' already exists.",
                                    code="duplicate",
                                    location=["identifier"],
                                )
                            ],
                            resource,
                        )
        except ValidationError:
            raise
        except Exception as e:
            raise_validation_error(
                [Issue(message=f"Database error on MRN check: {e}", code="processing", location=["Patient"])], resource
            )


async def _ensure_patient_exists(id_: str):
    """Ensure the patient exists by ID, otherwise raise a Not Found error."""
    existing = await patient_store.check_patient(id_)
    if not existing:
        raise_validation_error([Issue(message="Patient not found", code="not-found")], id_)


async def create_patient(resource: USCorePatient):
    """Create a new patient with the USCorePatient profile.

    Args:
        resource (USCorePatient): A USCorePatient resource to be saved.

    Returns:
        USCorePatient: The saved USCorePatient resource.

    """
    await _ensure_mrn_uniqueness(resource)

    id_ = str(uuid.uuid4())
    try:
        return await patient_store.save_patient(id_, resource)
    except ValidationError:
        raise
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on create: {e}", code="processing", location=["Patient"])], resource
        )


async def update_patient(id_: str, resource: USCorePatient):
    """Update an existing Patient.

    Args:
        id_ (str): The patient ID.
        resource (USCorePatient): The updated USCorePatient resource.

    Returns:
        USCorePatient: The updated USCorePatient resource.

    """
    try:
        await _ensure_patient_exists(id_)

        patient = await patient_store.update_patient(id_, resource)
        return patient
    except ValidationError:
        raise
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on update: {e}", code="processing", location=[f"Patient/{id_}"])], resource
        )


async def delete_patient(id_: str):
    """Delete a Patient by ID.

    Args:
        id_ (str): The patient ID to delete.

    Returns:
        dict: A dictionary indicating the deletion was successful.

    """
    try:
        await _ensure_patient_exists(id_)

        return await patient_store.delete_patient(id_)
    except ValidationError:
        raise
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on delete: {e}", code="processing", location=[f"Patient/{id_}"])], id_
        )


async def read_patient(id_: str):
    """Read a Patient by ID.

    Args:
        id_ (str): The patient ID to read.

    Returns:
        dict: The USCorePatient resource as a dictionary.

    """
    try:
        patient = await patient_store.read_patient(id_)
        if not patient:
            raise_validation_error([Issue(message="Patient not found", code="not-found")], id_)

        return patient
    except ValidationError:
        raise
    except Exception as e:
        raise_validation_error(
            [Issue(message=f"Database error on read: {e}", code="processing", location=[f"Patient/{id_}"])], id_
        )
