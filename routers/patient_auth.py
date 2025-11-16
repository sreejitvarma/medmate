from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta, date
import bcrypt
import schemas
import crud
import models
import schedule_crud
from auth import (
    get_db,
    authenticate_patient,
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    get_current_patient
)

router = APIRouter(prefix="/patient-auth", tags=["Patient Authentication"])


@router.post("/register", response_model=schemas.PatientResponse)
def patient_register(patient: schemas.PatientCreate, db: Session = Depends(get_db)):
    """
    Patient self-registration endpoint.
    
    Allows patients to create their own accounts without needing a caregiver.
    """
    # Check if patient with this email already exists
    existing_patient = db.query(models.Patient).filter(models.Patient.email == patient.email).first()
    if existing_patient:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Patient with this email already exists"
        )
    
    # Hash the password
    hashed_password = bcrypt.hashpw(patient.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Create patient without caregiver_id (self-registered)
    db_patient = models.Patient(
        name=patient.name,
        age=patient.age,
        medical_history=patient.medical_history,
        contact_info=patient.contact_info,
        email=patient.email,
        password=hashed_password,  # Use 'password' not 'hashed_password'
        caregiver_id=None  # Self-registered patients don't have a caregiver initially
    )
    
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    
    return db_patient


@router.post("/login", response_model=schemas.Token)
def patient_login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Patient login - returns JWT token for patient access.
    
    Patients can use their email and password to login and view their own information.
    """
    patient = authenticate_patient(db, form_data.username, form_data.password)
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": patient.email, "type": "patient", "id": patient.id},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.PatientResponse)
def get_patient_profile(
    current_patient: models.Patient = Depends(get_current_patient),
    db: Session = Depends(get_db)
):
    """
    Get current patient's profile information.
    """
    return current_patient


@router.get("/my-medications", response_model=list[schemas.MedicationResponse])
def get_my_medications(
    current_patient: models.Patient = Depends(get_current_patient),
    db: Session = Depends(get_db)
):
    """
    Get all medications for the current patient.
    """
    return crud.get_medications_by_patient(db=db, patient_id=current_patient.id)


@router.get("/today-schedule", response_model=list[schemas.TodayScheduleItem])
def get_today_schedule(
    current_patient: models.Patient = Depends(get_current_patient),
    db: Session = Depends(get_db)
):
    """
    Get today's medication schedule for the current patient.
    Shows all doses scheduled for today with their status (pending/taken/missed).
    """
    return schedule_crud.get_today_schedule(db, patient_id=current_patient.id, target_date=date.today())


@router.post("/mark-dose", status_code=200)
def mark_dose(
    req: schemas.MarkDoseRequest,
    current_patient: models.Patient = Depends(get_current_patient),
    db: Session = Depends(get_db)
):
    """
    Mark a dose as taken or missed.
    Patient can track their medication adherence by marking each dose.
    """
    try:
        log = schedule_crud.mark_dose(db, patient_id=current_patient.id, req=req)
        return {"status": "success", "message": f"Dose marked as {req.status}", "log_id": log.id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/adherence-summary", response_model=schemas.AdherenceSummary)
def get_adherence_summary(
    days: int = 7,
    current_patient: models.Patient = Depends(get_current_patient),
    db: Session = Depends(get_db)
):
    """
    Get adherence summary for the current patient over the specified number of days.
    Shows percentage of doses taken vs missed.
    """
    return schedule_crud.adherence_summary(db, patient_id=current_patient.id, days=days)
