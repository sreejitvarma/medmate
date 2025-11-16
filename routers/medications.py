from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import schemas
import crud
import models
from auth import get_db, get_current_caregiver

router = APIRouter(prefix="/medications", tags=["Medications"])


@router.post("/", response_model=schemas.MedicationResponse, status_code=status.HTTP_201_CREATED)
def create_medication(
    medication: schemas.MedicationCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Create a new medication for a patient.
    
    Only accessible by authenticated caregivers. The medication can only be created for patients 
    that belong to the logged-in caregiver.
    
    - **name**: Medication name (required)
    - **dosage**: Dosage information (required)
    - **frequency**: How often to take (required)
    - **instructions**: Additional instructions (optional)
    - **patient_id**: ID of the patient this medication is for (required)
    - **start_date**: When to start medication (optional, defaults to now)
    - **end_date**: When to end medication (optional)
    - **active**: Whether medication is currently active (optional, defaults to true)
    """
    db_medication = crud.create_medication(db=db, medication=medication, caregiver_id=current_user.id)
    if db_medication is None:
        raise HTTPException(
            status_code=403,
            detail="Patient not found or not authorized to add medications for this patient"
        )
    return db_medication


@router.get("/", response_model=List[schemas.MedicationResponse])
def read_all_medications(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Get all medications for all patients of the current caregiver.
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    """
    medications = crud.get_medications_by_caregiver(db, caregiver_id=current_user.id, skip=skip, limit=limit)
    return medications


@router.get("/patient/{patient_id}", response_model=List[schemas.MedicationResponse])
def read_medications_by_patient(
    patient_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Get all medications for a specific patient.
    
    Only returns medications if the patient belongs to the current caregiver.
    """
    # Verify the patient belongs to the current caregiver
    db_patient = crud.get_patient(db, patient_id=patient_id)
    if db_patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    if db_patient.caregiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this patient's medications")
    
    medications = crud.get_medications_by_patient(db, patient_id=patient_id, skip=skip, limit=limit)
    return medications


@router.get("/{medication_id}", response_model=schemas.MedicationResponse)
def read_medication(
    medication_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Get a specific medication by ID.
    
    Only returns the medication if it belongs to a patient of the current caregiver.
    """
    db_medication = crud.get_medication(db, medication_id=medication_id)
    if db_medication is None:
        raise HTTPException(status_code=404, detail="Medication not found")
    
    # Verify the medication belongs to a patient of the current caregiver
    db_patient = crud.get_patient(db, patient_id=db_medication.patient_id)
    if db_patient.caregiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this medication")
    
    return db_medication


@router.put("/{medication_id}", response_model=schemas.MedicationResponse)
def update_medication(
    medication_id: int,
    medication_update: schemas.MedicationUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Update a medication's information.
    
    Only the caregiver who owns the patient can update their medications.
    All fields are optional - only provided fields will be updated.
    """
    db_medication = crud.get_medication(db, medication_id=medication_id)
    if db_medication is None:
        raise HTTPException(status_code=404, detail="Medication not found")
    
    # Verify the medication belongs to a patient of the current caregiver
    db_patient = crud.get_patient(db, patient_id=db_medication.patient_id)
    if db_patient.caregiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this medication")
    
    updated_medication = crud.update_medication(db, medication_id=medication_id, medication_update=medication_update)
    return updated_medication


@router.delete("/{medication_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_medication(
    medication_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_caregiver)
):
    """
    Delete a medication.
    
    Only the caregiver who owns the patient can delete their medications.
    """
    db_medication = crud.get_medication(db, medication_id=medication_id)
    if db_medication is None:
        raise HTTPException(status_code=404, detail="Medication not found")
    
    # Verify the medication belongs to a patient of the current caregiver
    db_patient = crud.get_patient(db, patient_id=db_medication.patient_id)
    if db_patient.caregiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this medication")
    
    crud.delete_medication(db, medication_id=medication_id)
    return None
