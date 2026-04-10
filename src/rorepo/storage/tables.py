"""Database table definitions for the application."""

from piccolo.table import Table
from piccolo.columns import Varchar, JSON, UUID


class PatientTable(Table):
    """Stores Patient resources with FHIR-compliant structure."""

    id = UUID(primary_key=True)  # FHIR resource ID
    # Optional: indexed fields for queries
    family_name = Varchar(length=100, index=True, null=True)
    given_name = Varchar(length=100, index=True, null=True)
    birth_date = Varchar(length=20, index=True, null=True)
    mrn = Varchar(length=100, index=True, null=True)

    data = JSON()  # Full Patient resource as JSON


class ServiceRequestTable(Table):
    """Stores ServiceRequest resources with FHIR-compliant structure."""

    id = UUID(primary_key=True)  # FHIR resource ID
    code = Varchar(length=100, index=True, null=True)  # optional searchable field
    status = Varchar(length=50, index=True, null=True)  # optional searchable field
    patient_ref = Varchar(null=True)
    based_on_ref = Varchar(length=100, index=True, null=True)  # reference to basedOn ServiceRequest
    data = JSON()  # Full ServiceRequest resource as JSON


class AppointmentTable(Table):
    """Stores Appointment resources with FHIR-compliant structure."""

    id = UUID(primary_key=True)  # FHIR resource ID
    status = Varchar(length=50, index=True, null=True)  # booked, arrived, fulfilled, cancelled
    start = Varchar(length=30, index=True, null=True)  # start datetime (ISO string)
    end = Varchar(length=30, index=True, null=True)  # end datetime (ISO string)
    patient_ref = Varchar(length=100, index=True, null=True)  # reference to Patient resource
    device_ref = Varchar(length=100, index=True, null=True)  # reference to Device resource

    data = JSON()  # Full Appointment resource as JSON


class RadiotherapyTreatmentSessionTable(Table):
    """Stores RadiotherapyTreatmentSession resources with FHIR-compliant structure."""

    id = UUID(primary_key=True)  # FHIR resource ID
    status = Varchar(length=50, index=True, null=True)  # planned, arrived, in-progress, finished, cancelled
    start = Varchar(length=30, index=True, null=True)  # period.start datetime (ISO string)
    end = Varchar(length=30, index=True, null=True)  # period.end datetime (ISO string)
    patient_ref = Varchar(length=100, index=True, null=True)  # reference to Patient resource
    location_ref = Varchar(length=100, index=True, null=True)  # reference to Location resource

    data = JSON()  # Full RadiotherapyTreatmentSession resource as JSON


class RadiotherapyTreatedPlanTable(Table):
    """Stores RadiotherapyTreatedPlan resources with FHIR-compliant structure."""

    id = UUID(primary_key=True)  # FHIR resource ID
    status = Varchar(length=50, index=True, null=True)  # completed, entered-in-error, etc.
    start = Varchar(length=30, index=True, null=True)  # performedPeriod.start datetime (ISO string)
    end = Varchar(length=30, index=True, null=True)  # performedPeriod.end datetime (ISO string)
    patient_ref = Varchar(length=100, index=True, null=True)  # reference to Patient resource
    part_of_ref = Varchar(length=100, index=True, null=True)  # reference to RadiotherapyTreatmentPlan or ServiceRequest

    data = JSON()  # Full RadiotherapyTreatedPlan resource as JSON


class RadiotherapyTreatmentPlanTable(Table):
    """Stores RadiotherapyTreatmentPlan resources with FHIR-compliant structure.

    NOTE: Although this separate table exists, the RadiotherapyTreatmentPlan API
    currently reuses the ServiceRequest storage layer and writes to RadiotherapyTreatmentPlanTable
    due to model inheritance.
    """

    id = UUID(primary_key=True)  # FHIR resource ID
    status = Varchar(length=50, index=True, null=True)  # active, completed, etc.
    intent = Varchar(length=50, index=True, null=True)  # plan, order, etc.
    patient_ref = Varchar(length=100, index=True, null=True)  # reference to Patient resource
    course_prescription_ref = Varchar(length=100, index=True, null=True)  # reference to course prescription

    data = JSON()  # Full RadiotherapyTreatmentPlan resource as JSON
