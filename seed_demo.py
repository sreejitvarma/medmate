#!/usr/bin/env python3
"""
Seed Demo Data for MedMate
Creates demo caregiver, patients, and medications with schedules
"""
from sqlalchemy.orm import Session
from database import SessionLocal
from datetime import date, timedelta
import models
import bcrypt


def get_or_create_user(db: Session, email: str, password: str, full_name: str):
    """Get existing user or create new one"""
    user = db.query(models.User).filter(models.User.email == email).first()
    if user:
        return user, False
    
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user = models.User(email=email, password=hashed, full_name=full_name, role="caregiver")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user, True


def get_or_create_patient(db: Session, caregiver_id: int, name: str, email: str = None, 
                          password: str = None, **kwargs):
    """Get existing patient or create new one"""
    if email:
        existing = db.query(models.Patient).filter(models.Patient.email == email).first()
    else:
        existing = db.query(models.Patient).filter(
            models.Patient.name == name,
            models.Patient.caregiver_id == caregiver_id
        ).first()
    
    if existing:
        return existing, False
    
    hashed = None
    if password:
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    
    patient = models.Patient(
        name=name,
        email=email,
        password=hashed,
        caregiver_id=caregiver_id,
        **kwargs
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient, True


def get_or_create_medication(db: Session, patient_id: int, name: str, dosage: str, 
                             frequency: str, **kwargs):
    """Get existing medication or create new one"""
    existing = db.query(models.Medication).filter(
        models.Medication.patient_id == patient_id,
        models.Medication.name == name
    ).first()
    
    if existing:
        return existing, False
    
    medication = models.Medication(
        patient_id=patient_id,
        name=name,
        dosage=dosage,
        frequency=frequency,
        **kwargs
    )
    db.add(medication)
    db.commit()
    db.refresh(medication)
    return medication, True


def seed_demo_data():
    """Seed the database with demo data"""
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("  Seeding Demo Data for MedMate")
        print("=" * 60)
        
        # Create demo caregiver
        print("\n1. Creating demo caregiver...")
        caregiver, created = get_or_create_user(
            db, 
            "demo@medmate.com", 
            "demo123456", 
            "Dr. Demo Caregiver"
        )
        if created:
            print(f"   ✓ Caregiver created: {caregiver.email}")
        else:
            print(f"   ℹ️  Caregiver already exists: {caregiver.email}")
        
        # Create patient 1 (without login)
        print("\n2. Creating patients...")
        patient1, created = get_or_create_patient(
            db,
            caregiver.id,
            "Alice Johnson",
            email=None,
            password=None,
            age=72,
            contact_info="555-1010",
            phone_number="+1234567890",
            medical_history="Hypertension, High cholesterol"
        )
        if created:
            print(f"   ✓ Patient created: {patient1.name} (no login)")
        else:
            print(f"   ℹ️  Patient already exists: {patient1.name}")
        
        # Create patient 2 (with login)
        patient2, created = get_or_create_patient(
            db,
            caregiver.id,
            "Bob Singh",
            email="bob.patient@medmate.com",
            password="patient123",
            age=64,
            contact_info="555-2020",
            phone_number="+1234567891",
            medical_history="Type 2 Diabetes"
        )
        if created:
            print(f"   ✓ Patient created: {patient2.name} (with login)")
        else:
            print(f"   ℹ️  Patient already exists: {patient2.name}")
        
        # Create medications for patient 1
        print("\n3. Creating medications with schedules...")
        today = date.today()
        
        med1, created = get_or_create_medication(
            db,
            patient1.id,
            "Amlodipine",
            "5mg",
            "Once daily",
            instructions="Take in the morning with water",
            active=True,
            start_date=today,
            end_date=today + timedelta(days=90),
            scheduled_times=["08:00"],
            repeat_days=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            reminder_enabled=True
        )
        if created:
            print(f"   ✓ Medication created: {med1.name} for {patient1.name}")
        else:
            print(f"   ℹ️  Medication already exists: {med1.name}")
        
        med2, created = get_or_create_medication(
            db,
            patient1.id,
            "Atorvastatin",
            "20mg",
            "Once daily at night",
            instructions="Take before bedtime",
            active=True,
            start_date=today,
            end_date=today + timedelta(days=90),
            scheduled_times=["21:00"],
            repeat_days=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            reminder_enabled=True
        )
        if created:
            print(f"   ✓ Medication created: {med2.name} for {patient1.name}")
        else:
            print(f"   ℹ️  Medication already exists: {med2.name}")
        
        # Create medications for patient 2
        med3, created = get_or_create_medication(
            db,
            patient2.id,
            "Metformin",
            "500mg",
            "Twice daily",
            instructions="Take with meals",
            active=True,
            start_date=today,
            end_date=today + timedelta(days=90),
            scheduled_times=["08:00", "20:00"],
            repeat_days=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            reminder_enabled=True
        )
        if created:
            print(f"   ✓ Medication created: {med3.name} for {patient2.name}")
        else:
            print(f"   ℹ️  Medication already exists: {med3.name}")
        
        med4, created = get_or_create_medication(
            db,
            patient2.id,
            "Insulin Glargine",
            "10 units",
            "Once daily at bedtime",
            instructions="Inject subcutaneously",
            active=True,
            start_date=today,
            end_date=today + timedelta(days=90),
            scheduled_times=["22:00"],
            repeat_days=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            reminder_enabled=True
        )
        if created:
            print(f"   ✓ Medication created: {med4.name} for {patient2.name}")
        else:
            print(f"   ℹ️  Medication already exists: {med4.name}")
        
        print("\n" + "=" * 60)
        print("✅ Demo data seeded successfully!")
        print("=" * 60)
        
        print("\n📋 Demo Credentials:")
        print("\n  👨‍⚕️ Caregiver Login:")
        print("     Email: demo@medmate.com")
        print("     Password: demo123456")
        
        print("\n  🏥 Patient Login (Bob Singh):")
        print("     Email: bob.patient@medmate.com")
        print("     Password: patient123")
        
        print("\n  📊 Demo Data Summary:")
        print(f"     - 1 caregiver")
        print(f"     - 2 patients (1 with login, 1 without)")
        print(f"     - 4 medications with scheduled times")
        print(f"     - All medications have reminder_enabled = True")
        
        print("\n🚀 Next Steps:")
        print("   1. Start the backend: python3 -m uvicorn project:app --reload")
        print("   2. Open API docs: http://localhost:8000/docs")
        print("   3. Test the endpoints with demo credentials")
        print("   4. Or use the React frontend (coming next)")
        
    except Exception as e:
        print(f"\n❌ Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
