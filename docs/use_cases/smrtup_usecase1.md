
# Use Case: Schedule and Review Delivery Workflow

## **Capabilities**

- Scheduling treatment sessions at the **TMS** for appointments defined in the **ROIS**.
- Reviewing treatment sessions at the **ROIS**.

> **Note:** Exchange of treatment prescription is not included.

## **Sequence Diagram**
```mermaid
--8<-- "docs/diagrams/smrtup_usecase1.mmd"
```

## **Preconditions**

- Patient information including a primary identifier assigned by the ROIS or an HIS can be created or imported in the **ROIS**
- A treatment prescription including a treatment course and treatment phases can be created in the **ROIS**.

## **Main Success Scenario**

1. **Create Patient in ROIS**

    - **Trigger:** A user action or automated trigger initiates creation of a new patient in ROIS.  
    - ROIS creates or imports the patient internally.  
    - ROIS automatically sends a FHIR `create` interaction to ROREPO to create a `Patient` resource.  

2. **Schedule Appointments in ROIS**

    - **Trigger:** A user action or automated trigger initiates scheduling of fraction appointments for the prescribed course on the designated treatment unit.  
    - ROIS schedules appointments internally.  
    - ROIS automatically sends a FHIR `create` interaction with a `Bundle` of type `transaction` to ROREPO to create multiple `Appointment` resources.  

3. **Import and Approve Treatment Plans in TMS**

    - **Condition:** Treatment plans are available in TMS
    - **Trigger:** A user action or automated trigger initiates import of one or more treatment plans for the prescribed course.  
    - TMS imports one or more `DICOM RT (Ion) Plan` internally.  
    - **Trigger:** A user action initiates approval of the treatment plans.  
    - TMS marks plans as approved internally.  
    - TMS automatically sends a FHIR `create` interaction with a `Bundle` of type `transaction` to ROREPO to create multiple `Radiotherapy Treatment Plan` resources. 

4. **Retrieve Appointments in TMS**

    - TMS automatically sends a FHIR `search` interaction to ROREPO to retrieve `Appointment` resources for the patient whose plans have been approved.  

5. **Schedule Treatment Sessions in TMS**

    - **Trigger:** A user action or automated trigger initiates scheduling of treatment sessions for the approved plans.  
    - TMS schedules sessions internally.  
    - TMS automatically sends a FHIR `create` interaction with a `Bundle` of type `transaction` to ROREPO to create multiple `planned` `Radiotherapy Treatment Session` resources.  

6. **Check-In Patient at ROIS**

    - **Trigger:** A user or patient action initiates check-in at ROIS.  
    - ROIS checks-in the patient internally.
    - ROIS automatically sends a FHIR `search` interaction to ROREPO to retrieve the patient’s `Radiotherapy Treatment Session` scheduled for today.  
    - ROIS automatically sends a FHIR `update` interaction to ROREPO to set the session status to `arrived` 

7. **Check-In Patient at TMS**

    - **Trigger:** TMS polls for checked-in patients for the treatment devices it manages.  
    - TMS automatically sends a FHIR `search` interaction to ROREPO to find sessions with `arrived` status.  
    - TMS performs its own patient check-in internally for sessions that have been updated to an `arrived` status.
    - TMS makes sure a corresponding `SCHEDULED` `UPS worklist item` is in the `READY` state 

8. **Start Treatment Session in TMS**

    - **Trigger:** TMS `UPS worklist item` state is set to `IN-PROGRESS` by TDD.  
    - TMS automatically sends a FHIR `update` interaction to ROREPO to set the corresponding session status to `in-progress`.  

9. **Close Treatment Session in TMS**

    - **Trigger:** TMS `UPS worklist item` state is set to `COMPLETE` by TDD.  
    - TMS automatically sends a FHIR `update` interaction to ROREPO to set the session status to `finished`.  
    - TMS automatically sends a FHIR `create` interaction with a `Bundle` of type `transaction` to ROREPO to create multiple `Radiotherapy Treated Plan` resources based on UPS performed information.  

## **Extensions**

- **9a. Session interrupted**

    - *Trigger:** TMS `UPS worklist item` state is set to `CANCELED` by TDD.
    - TMS updates status or `cancelled` along with a reason code.

## **Postconditions**

- `Patient`, `Appointment` and `Radiotherapy Treatment Plan` resources are registered in ROREPO.  
- `Radiotherapy Treatment Session` resources are scheduled and tracked in ROREPO. 
- Completed sessions have corresponding `Radiotherapy Treated Plan` resources stored.  

## **References**

- [FHIR Patient Resource](https://www.hl7.org/fhir/patient.html)
- [FHIR Appointment Resource](https://www.hl7.org/fhir/appointment.html)
- [FHIR Radiotherapy Treatment Session Resource Profile](https://build.fhir.org/ig/HL7/codex-radiation-therapy/StructureDefinition-codexrt-radiotherapy-treatment-session.html)
- [FHIR Radiotherapy Treatment Plan Resource Profile](https://build.fhir.org/ig/HL7/codex-radiation-therapy/StructureDefinition-codexrt-radiotherapy-treatment-plan.html)
- [FHIR Radiotherapy Treated Plan Resource Profile](https://build.fhir.org/ig/HL7/codex-radiation-therapy/StructureDefinition-codexrt-radiotherapy-treated-plan.htmll)

