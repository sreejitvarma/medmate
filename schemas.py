from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List, Union, Literal
from datetime import datetime, date


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


# Patient Schemas
class PatientBase(BaseModel):
    name: str
    age: Optional[int] = None
    medical_history: Optional[str] = None
    contact_info: Optional[str] = None
    phone_number: Optional[str] = None  # For WhatsApp reminders
    email: Optional[Union[EmailStr, str]] = None  # For patient login


class PatientCreate(PatientBase):
    password: Optional[str] = None  # Optional password for patient login
    
    @field_validator('email', mode='before')
    @classmethod
    def empty_string_to_none(cls, v):
        """Convert empty string to None for email"""
        if v == '':
            return None
        return v
    
    @field_validator('password', mode='before')
    @classmethod
    def validate_password(cls, v):
        """Validate password - convert empty string to None, check length if provided"""
        if v == '' or v is None:
            return None
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters long')
        return v


class PatientUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    medical_history: Optional[str] = None
    contact_info: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None


class PatientResponse(PatientBase):
    id: int
    caregiver_id: Optional[int] = None  # Make optional for self-registered patients
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PatientLogin(BaseModel):
    email: EmailStr
    password: str


# Medication Schemas
class MedicationBase(BaseModel):
    name: str
    dosage: str
    frequency: str
    instructions: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    active: bool = True
    # Scheduling fields
    scheduled_times: Optional[List[str]] = None  # e.g., ["08:00", "20:00"]
    repeat_days: Optional[List[Literal["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]]] = None
    reminder_enabled: Optional[bool] = False


class MedicationCreate(MedicationBase):
    patient_id: int


class MedicationUpdate(BaseModel):
    name: Optional[str] = None
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    instructions: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    active: Optional[bool] = None
    scheduled_times: Optional[List[str]] = None
    repeat_days: Optional[List[Literal["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]]] = None
    reminder_enabled: Optional[bool] = None


class MedicationResponse(MedicationBase):
    id: int
    patient_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Extended responses with relationships
class PatientWithMedications(PatientResponse):
    medications: List[MedicationResponse] = []


class UserWithPatients(UserResponse):
    patients: List[PatientResponse] = []


# Scheduling and Adherence Schemas
class TodayScheduleItem(BaseModel):
    medication_id: int
    medication_name: str
    scheduled_time: datetime
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    instructions: Optional[str] = None
    status: Literal["pending", "taken", "missed"]
    taken_time: Optional[datetime] = None
    log_id: Optional[int] = None


class MarkDoseRequest(BaseModel):
    medication_id: int
    scheduled_time: datetime
    status: Literal["taken", "missed"]
    notes: Optional[str] = None


class AdherenceSummary(BaseModel):
    patient_id: int
    patient_name: str
    days: int
    total_doses: int
    taken: int
    missed: int
    pending: int
    adherence_rate: float  # percentage
