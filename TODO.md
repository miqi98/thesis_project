# Ruff Linting Fixes - Progress Tracker

## API Files
- [x] Fix `src/rorepo/api/radiotherapy_course_prescription.py` - Add docstring to `create_course_prescription`
- [x] Fix `src/rorepo/api/service_request.py` - Add docstrings to `create_service_request` and `read_service_request`

## Migration Files
- [x] Fix `src/rorepo/core/piccolo_migrations/core_2025_12_09t10_18_03_287195.py` - Add module docstring
- [x] Fix `src/rorepo/core/piccolo_migrations/core_2025_12_09t10_38_34_422123.py` - Add module and function docstrings

## Model Files
- [x] Fix `src/rorepo/models/Appointment_model.py` - Fix docstring formatting (D204, D205)
- [x] Fix `src/rorepo/models/patient_model.py` - Add method docstring
- [x] Fix `src/rorepo/models/radiotherapy_course_prescription_model.py` - Fix docstring formatting (D205)
- [x] Fix `src/rorepo/models/service_request_model.py` - Fix docstring formatting and add method docstring

## Service Files
- [x] Fix `src/rorepo/service/patient_service.py` - Add module docstring and function docstring
- [x] Fix `src/rorepo/service/radiotherapy_course_prescription_service.py` - Add module docstring
- [x] Fix `src/rorepo/service/service_request_service.py` - Add module docstring

## Storage Files
- [x] Fix `src/rorepo/storage/service_request_store.py` - Add module docstring and function docstring

## Verification
- [x] Run `ruff check src/rorepo` to verify all errors are fixed ✅ All checks passed!
