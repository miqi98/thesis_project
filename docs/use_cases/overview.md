# Use Cases Overview

In the development of the **IHE-RO SMRT Integration Profile**, several use cases with different levels of complexity are considered.  
All use cases share the same scope, goal and actors.

## **Scope**
Shared Management of Radiation Treatments across heterogeneous **Radiation Oncology Information System (ROIS)**, **Treatment Management System (TMS)** and **Treatment Delivery Devices (TDD)** environments, including systems from different vendors or different versions of systems from the same vendor.  
This configuration is usually referred to as an **“island architecture”**, where standalone **TDD** operate with their own **TMS** or a secondary **ROIS**, separate from the main **ROIS**.

## **Goal**
Provide interoperability between the _**main**_ **ROIS** and standalone **Treatment Delivery Devices (TDD)** grouped with their own **TMS** or part of an “island” with a _**secondary**_ **ROIS**.

## **Primary Actor**
 - **ROIS** (The _**Main**_ **Radiation Oncology Information System**).

## **Supporting Actors**
- **ROREPO** - The **Radiation Oncology Repository** of FHIR resources, acting as a _**bridge**_ between the **ROIS** and **TDD/TMS** _**Islands**_.
- **TMS** - *Treatment Management System* associated with one or more *Treatment Delivery Device (TDD)*.

## **Use Cases for interoperability between ROIS and TDD/TMS Islands**

- [Use Case 1](./smrtup_usecase1.md) - Schedule and Review Delivery Workflow
- [Use Case 2](./smrtup_usecase2.md) - Prescribe, Schedule and Review Delivery Workflow
