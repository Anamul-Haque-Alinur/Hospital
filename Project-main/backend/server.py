from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, date, time

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Patient Models
class Patient(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    phone: str
    date_of_birth: date
    gender: str
    address: str
    emergency_contact: str
    medical_history: Optional[str] = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PatientCreate(BaseModel):
    name: str
    email: str
    phone: str
    date_of_birth: date
    gender: str
    address: str
    emergency_contact: str
    medical_history: Optional[str] = ""

# Doctor Models
class Doctor(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    phone: str
    specialization: str
    qualification: str
    experience_years: int
    availability_schedule: List[str] = []  # Days available
    consultation_fee: float
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DoctorCreate(BaseModel):
    name: str
    email: str
    phone: str
    specialization: str
    qualification: str
    experience_years: int
    availability_schedule: List[str] = []
    consultation_fee: float

# Appointment Models
class Appointment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    patient_id: str
    patient_name: str
    doctor_id: str
    doctor_name: str
    appointment_date: date
    appointment_time: str
    status: str = "scheduled"  # scheduled, completed, cancelled
    notes: Optional[str] = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AppointmentCreate(BaseModel):
    patient_id: str
    doctor_id: str
    appointment_date: date
    appointment_time: str
    notes: Optional[str] = ""

# Medical Record Models
class MedicalRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    patient_id: str
    doctor_id: str
    visit_date: date
    diagnosis: str
    prescription: str
    notes: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class MedicalRecordCreate(BaseModel):
    patient_id: str
    doctor_id: str
    visit_date: date
    diagnosis: str
    prescription: str
    notes: str

# Basic routes
@api_router.get("/")
async def root():
    return {"message": "Hospital Management System API"}

# Patient routes
@api_router.post("/patients", response_model=Patient)
async def create_patient(patient: PatientCreate):
    patient_dict = patient.dict()
    # Convert date to string for MongoDB storage
    if isinstance(patient_dict.get('date_of_birth'), date):
        patient_dict['date_of_birth'] = patient_dict['date_of_birth'].isoformat()
    patient_obj = Patient(**patient_dict)
    # Convert date to string for storage
    patient_storage_dict = patient_obj.dict()
    if isinstance(patient_storage_dict.get('date_of_birth'), date):
        patient_storage_dict['date_of_birth'] = patient_storage_dict['date_of_birth'].isoformat()
    await db.patients.insert_one(patient_storage_dict)
    return patient_obj

@api_router.get("/patients", response_model=List[Patient])
async def get_patients():
    patients = await db.patients.find().to_list(1000)
    # Convert date strings back to date objects
    for patient in patients:
        if isinstance(patient.get('date_of_birth'), str):
            patient['date_of_birth'] = datetime.fromisoformat(patient['date_of_birth']).date()
    return [Patient(**patient) for patient in patients]

@api_router.get("/patients/{patient_id}", response_model=Patient)
async def get_patient(patient_id: str):
    patient = await db.patients.find_one({"id": patient_id})
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    # Convert date string back to date object
    if isinstance(patient.get('date_of_birth'), str):
        patient['date_of_birth'] = datetime.fromisoformat(patient['date_of_birth']).date()
    return Patient(**patient)

# Doctor routes
@api_router.post("/doctors", response_model=Doctor)
async def create_doctor(doctor: DoctorCreate):
    doctor_dict = doctor.dict()
    doctor_obj = Doctor(**doctor_dict)
    await db.doctors.insert_one(doctor_obj.dict())
    return doctor_obj

@api_router.get("/doctors", response_model=List[Doctor])
async def get_doctors():
    doctors = await db.doctors.find().to_list(1000)
    return [Doctor(**doctor) for doctor in doctors]

@api_router.get("/doctors/{doctor_id}", response_model=Doctor)
async def get_doctor(doctor_id: str):
    doctor = await db.doctors.find_one({"id": doctor_id})
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return Doctor(**doctor)

# Appointment routes
@api_router.post("/appointments", response_model=Appointment)
async def create_appointment(appointment: AppointmentCreate):
    # Get patient and doctor details
    patient = await db.patients.find_one({"id": appointment.patient_id})
    doctor = await db.doctors.find_one({"id": appointment.doctor_id})
    
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    appointment_dict = appointment.dict()
    appointment_dict["patient_name"] = patient["name"]
    appointment_dict["doctor_name"] = doctor["name"]
    
    # Convert date to string for MongoDB storage
    if isinstance(appointment_dict.get('appointment_date'), date):
        appointment_dict['appointment_date'] = appointment_dict['appointment_date'].isoformat()
    
    appointment_obj = Appointment(**appointment_dict)
    # Convert date to string for storage
    appointment_storage_dict = appointment_obj.dict()
    if isinstance(appointment_storage_dict.get('appointment_date'), date):
        appointment_storage_dict['appointment_date'] = appointment_storage_dict['appointment_date'].isoformat()
    await db.appointments.insert_one(appointment_storage_dict)
    return appointment_obj

@api_router.get("/appointments", response_model=List[Appointment])
async def get_appointments():
    appointments = await db.appointments.find().to_list(1000)
    # Convert date strings back to date objects
    for appointment in appointments:
        if isinstance(appointment.get('appointment_date'), str):
            appointment['appointment_date'] = datetime.fromisoformat(appointment['appointment_date']).date()
    return [Appointment(**appointment) for appointment in appointments]

@api_router.get("/appointments/patient/{patient_id}", response_model=List[Appointment])
async def get_patient_appointments(patient_id: str):
    appointments = await db.appointments.find({"patient_id": patient_id}).to_list(1000)
    # Convert date strings back to date objects
    for appointment in appointments:
        if isinstance(appointment.get('appointment_date'), str):
            appointment['appointment_date'] = datetime.fromisoformat(appointment['appointment_date']).date()
    return [Appointment(**appointment) for appointment in appointments]

@api_router.get("/appointments/doctor/{doctor_id}", response_model=List[Appointment])
async def get_doctor_appointments(doctor_id: str):
    appointments = await db.appointments.find({"doctor_id": doctor_id}).to_list(1000)
    # Convert date strings back to date objects
    for appointment in appointments:
        if isinstance(appointment.get('appointment_date'), str):
            appointment['appointment_date'] = datetime.fromisoformat(appointment['appointment_date']).date()
    return [Appointment(**appointment) for appointment in appointments]

@api_router.put("/appointments/{appointment_id}")
async def update_appointment_status(appointment_id: str, status: str):
    result = await db.appointments.update_one(
        {"id": appointment_id}, 
        {"$set": {"status": status}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return {"message": "Appointment status updated"}

# Medical Record routes
@api_router.post("/medical-records", response_model=MedicalRecord)
async def create_medical_record(record: MedicalRecordCreate):
    record_dict = record.dict()
    # Convert date to string for MongoDB storage
    if isinstance(record_dict.get('visit_date'), date):
        record_dict['visit_date'] = record_dict['visit_date'].isoformat()
    record_obj = MedicalRecord(**record_dict)
    # Convert date to string for storage
    record_storage_dict = record_obj.dict()
    if isinstance(record_storage_dict.get('visit_date'), date):
        record_storage_dict['visit_date'] = record_storage_dict['visit_date'].isoformat()
    await db.medical_records.insert_one(record_storage_dict)
    return record_obj

@api_router.get("/medical-records/patient/{patient_id}", response_model=List[MedicalRecord])
async def get_patient_medical_records(patient_id: str):
    records = await db.medical_records.find({"patient_id": patient_id}).to_list(1000)
    # Convert date strings back to date objects
    for record in records:
        if isinstance(record.get('visit_date'), str):
            record['visit_date'] = datetime.fromisoformat(record['visit_date']).date()
    return [MedicalRecord(**record) for record in records]

# Dashboard stats
@api_router.get("/dashboard/stats")
async def get_dashboard_stats():
    total_patients = await db.patients.count_documents({})
    total_doctors = await db.doctors.count_documents({})
    total_appointments = await db.appointments.count_documents({})
    pending_appointments = await db.appointments.count_documents({"status": "scheduled"})
    
    return {
        "total_patients": total_patients,
        "total_doctors": total_doctors,
        "total_appointments": total_appointments,
        "pending_appointments": pending_appointments
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()