from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Boolean, Date, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from database import Base
from datetime import datetime
import enum

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, default="caregiver")
    full_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patients = relationship("Patient", back_populates="caregiver", cascade="all, delete-orphan")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)  # For patient login
    password = Column(String, nullable=True)  # For patient login
    age = Column(Integer, nullable=True)
    medical_history = Column(Text, nullable=True)
    contact_info = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)  # For WhatsApp reminders (E.164 format recommended)
    caregiver_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Make nullable for self-registration
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    caregiver = relationship("User", back_populates="patients")
    medications = relationship("Medication", back_populates="patient", cascade="all, delete-orphan")


class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    dosage = Column(String, nullable=False)
    frequency = Column(String, nullable=False)  # e.g., "twice daily", "once every 8 hours"
    instructions = Column(Text, nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    active = Column(Boolean, default=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    
    # Scheduling fields
    scheduled_times = Column(JSONB, nullable=True)  # e.g., ["08:00", "20:00"]
    repeat_days = Column(JSONB, nullable=True)  # e.g., ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    reminder_enabled = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="medications")
    logs = relationship("MedicationLog", back_populates="medication", cascade="all, delete-orphan")


class DoseStatus(str, enum.Enum):
    pending = "pending"
    taken = "taken"
    missed = "missed"


class MedicationLog(Base):
    __tablename__ = "medication_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    medication_id = Column(Integer, ForeignKey("medications.id", ondelete="CASCADE"), index=True, nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), index=True, nullable=False)
    scheduled_time = Column(DateTime, index=True, nullable=False)
    status = Column(Enum(DoseStatus), default=DoseStatus.pending, nullable=False)
    taken_time = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    medication = relationship("Medication", back_populates="logs")