"""Define the capability statement endpoint."""

from fastapi import APIRouter
from src.rorepo.helpers import cap_statement


router = APIRouter()


@router.get("/metadata", tags=["FHIR"])
def get_capability_statement():
    """Define the capability statement endpoint."""
    cap = cap_statement.build_capability_statement()
    return cap.dict()
