from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date
import schemas
import crud
import models
import schedule_crud
from auth import get_db, get_current_caregiver

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post("/", response_model=schemas.PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    patient: schemas.PatientCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Create a new patient.
    
    Only accessible by authenticated caregivers. The patient will be associated with the logged-in caregiver.
    
    - **name**: Patient's full name (required)
    - **age**: Patient's age (optional)
    - **medical_history**: Medical history notes (optional)
    - **contact_info**: Contact information (optional)
    """
    db_patient = crud.create_patient(db=db, patient=patient, caregiver_id=current_user.id)
    if db_patient is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A patient with email '{patient.email}' already exists. Please use a different email or leave it empty."
        )
    return db_patient


@router.get("/", response_model=List[schemas.PatientResponse])
def read_patients(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Get all patients for the current caregiver.
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    """
    patients = crud.get_patients_by_caregiver(db, caregiver_id=current_user.id, skip=skip, limit=limit)
    return patients


@router.get("/unlinked/all", response_model=List[schemas.PatientResponse])
def read_unlinked_patients(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Get all self-registered patients who don't have a caregiver yet.
    
    This allows caregivers to see patients who registered themselves
    and claim them to manage their medications.
    """
    unlinked_patients = db.query(models.Patient).filter(
        models.Patient.caregiver_id == None
    ).offset(skip).limit(limit).all()
    
    return unlinked_patients


@router.put("/{patient_id}/claim", response_model=schemas.PatientResponse)
def claim_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Claim an unlinked patient.
    
    Allows caregivers to take responsibility for self-registered patients
    who don't have a caregiver yet. Once claimed, the caregiver can
    prescribe medications for this patient.
    """
    db_patient = crud.get_patient(db, patient_id=patient_id)
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Check if patient already has a caregiver
    if db_patient.caregiver_id is not None:
        raise HTTPException(
            status_code=400, 
            detail="Patient already has a caregiver"
        )
    
    # Claim the patient
    db_patient.caregiver_id = current_user.id
    db.commit()
    db.refresh(db_patient)
    
    return db_patient


@router.get("/{patient_id}", response_model=schemas.PatientWithMedications)
def read_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Get a specific patient by ID.
    
    Only returns the patient if they belong to the current caregiver.
    Includes all medications for this patient.
    """
    db_patient = crud.get_patient(db, patient_id=patient_id)
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Verify the patient belongs to the current caregiver
    if db_patient.caregiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this patient")
    
    return db_patient


@router.put("/{patient_id}", response_model=schemas.PatientResponse)
def update_patient(
    patient_id: int,
    patient_update: schemas.PatientUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Update a patient's information.
    
    Only the caregiver who owns this patient can update them.
    All fields are optional - only provided fields will be updated.
    """
    db_patient = crud.get_patient(db, patient_id=patient_id)
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Verify the patient belongs to the current caregiver
    if db_patient.caregiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this patient")
    
    updated_patient = crud.update_patient(db, patient_id=patient_id, patient_update=patient_update)
    return updated_patient


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Delete a patient.
    
    Only the caregiver who owns this patient can delete them.
    This will also delete all associated medications.
    """
    db_patient = crud.get_patient(db, patient_id=patient_id)
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Verify the patient belongs to the current caregiver
    if db_patient.caregiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this patient")
    
    crud.delete_patient(db, patient_id=patient_id)
    return None


@router.get("/{patient_id}/schedule/today", response_model=list[schemas.TodayScheduleItem])
def get_patient_today_schedule(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Get today's medication schedule for a specific patient (caregiver view).
    Caregivers can monitor their patients' medication schedules.
    """
    # Verify patient belongs to caregiver
    patient = db.query(models.Patient).filter(
        models.Patient.id == patient_id,
        models.Patient.caregiver_id == current_user.id
    ).first()
    
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    return schedule_crud.get_today_schedule(db, patient_id=patient_id, target_date=date.today())


@router.get("/{patient_id}/adherence/summary", response_model=schemas.AdherenceSummary)
def get_patient_adherence_summary(
    patient_id: int,
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Get adherence summary for a specific patient (caregiver view).
    Shows how well the patient is adhering to their medication schedule.
    """
    # Verify patient belongs to caregiver
    patient = db.query(models.Patient).filter(
        models.Patient.id == patient_id,
        models.Patient.caregiver_id == current_user.id
    ).first()
    
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    return schedule_crud.adherence_summary(db, patient_id=patient_id, days=days)
