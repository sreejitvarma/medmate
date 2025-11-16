from sqlalchemy.orm import Session
from typing import List, Optional
import models
import schemas
from auth import get_password_hash


# User CRUD
def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        password=hashed_password,
        full_name=user.full_name
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()


# Patient CRUD
def create_patient(db: Session, patient: schemas.PatientCreate, caregiver_id: int):
    patient_data = patient.model_dump(exclude_unset=True)
    
    # Handle email - convert empty string to None
    if 'email' in patient_data and not patient_data['email']:
        patient_data['email'] = None
    
    # Check if email already exists (only if email is provided)
    if patient_data.get('email'):
        existing_patient = db.query(models.Patient).filter(
            models.Patient.email == patient_data['email']
        ).first()
        if existing_patient:
            return None  # Signal that patient already exists
    
    # Hash password if provided and not empty
    if patient_data.get('password') and patient_data['password'].strip():
        patient_data['password'] = get_password_hash(patient_data['password'])
    else:
        # Remove password field if not provided or empty (for patients without login access)
        patient_data.pop('password', None)
    
    # Set the caregiver_id
    patient_data['caregiver_id'] = caregiver_id
    
    db_patient = models.Patient(**patient_data)
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient


def get_patient_by_email(db: Session, email: str):
    return db.query(models.Patient).filter(models.Patient.email == email).first()


def get_patient(db: Session, patient_id: int):
    return db.query(models.Patient).filter(models.Patient.id == patient_id).first()


def get_patients_by_caregiver(db: Session, caregiver_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Patient).filter(
        models.Patient.caregiver_id == caregiver_id
    ).offset(skip).limit(limit).all()


def update_patient(db: Session, patient_id: int, patient_update: schemas.PatientUpdate):
    db_patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not db_patient:
        return None
    
    update_data = patient_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_patient, key, value)
    
    db.commit()
    db.refresh(db_patient)
    return db_patient


def delete_patient(db: Session, patient_id: int):
    db_patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if db_patient:
        db.delete(db_patient)
        db.commit()
        return True
    return False


# Medication CRUD
def create_medication(db: Session, medication: schemas.MedicationCreate, caregiver_id: int):
    # Verify the patient belongs to this caregiver
    patient = db.query(models.Patient).filter(
        models.Patient.id == medication.patient_id,
        models.Patient.caregiver_id == caregiver_id
    ).first()
    
    if not patient:
        return None
    
    db_medication = models.Medication(**medication.model_dump())
    db.add(db_medication)
    db.commit()
    db.refresh(db_medication)
    return db_medication


def get_medication(db: Session, medication_id: int):
    return db.query(models.Medication).filter(models.Medication.id == medication_id).first()


def get_medications_by_patient(db: Session, patient_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Medication).filter(
        models.Medication.patient_id == patient_id
    ).offset(skip).limit(limit).all()


def get_medications_by_caregiver(db: Session, caregiver_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Medication).join(models.Patient).filter(
        models.Patient.caregiver_id == caregiver_id
    ).offset(skip).limit(limit).all()


def update_medication(db: Session, medication_id: int, medication_update: schemas.MedicationUpdate):
    db_medication = db.query(models.Medication).filter(models.Medication.id == medication_id).first()
    if not db_medication:
        return None
    
    update_data = medication_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_medication, key, value)
    
    db.commit()
    db.refresh(db_medication)
    return db_medication


def delete_medication(db: Session, medication_id: int):
    db_medication = db.query(models.Medication).filter(models.Medication.id == medication_id).first()
    if db_medication:
        db.delete(db_medication)
        db.commit()
        return True
    return False
