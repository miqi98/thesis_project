from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()


@app.get("/")  # defines a specific endpoint that clients can call using the GET method. It’s like saying:
# “If someone asks for /, respond with this function.
def read_root():
    return {"message": "Hello"}


@app.get("/ping")
def ping():
    return {"status": "OK"}


class Patient(BaseModel):
    id: str
    name: str
    birthDate: str


@app.post("/Patient")
def create_patient(patient: Patient):
    return patient


class ServiceRequest(BaseModel):
    resourceType: str = "ServiceRequest"
    id: str
    status: str
    intent: str
    code: dict
    subject: dict
    extension: Optional[List[dict]] = None


@app.post("/ServiceRequest")
def create_request(request: ServiceRequest):
    return request


@app.post("/rois/ServiceRequest")
def create_rois_request(request: ServiceRequest):
    return {"actor": "ROIS", "data": request}


@app.post("/tms/ServiceRequest")
def create_tms_request(request: ServiceRequest):
    return {"actor": "TMS", "data": request}


@app.put("/rois/ServiceRequest")
def update_rois_request(request: ServiceRequest):
    return {"actor": "ROIS", "data": request}
