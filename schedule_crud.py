"""
Scheduling and Adherence CRUD operations
"""
from datetime import datetime, date, time as dtime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_
import models
import schemas

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _is_within_date_range(med: models.Medication, day: date) -> bool:
    """Check if a given day is within the medication's date range"""
    if med.start_date and day < med.start_date:
        return False
    if med.end_date and day > med.end_date:
        return False
    return True


def _is_day_allowed(med: models.Medication, day: date) -> bool:
    """Check if a given day is in the medication's repeat_days"""
    if not med.repeat_days:
        return True  # If no repeat_days specified, allow all days
    weekday = WEEKDAYS[day.weekday()]
    return weekday in med.repeat_days


def _build_schedule_items_for_day(med: models.Medication, day: date):
    """Build schedule items for a medication on a given day"""
    if not med.active or not med.scheduled_times:
        return []
    
    if not _is_within_date_range(med, day) or not _is_day_allowed(med, day):
        return []
    
    items = []
    for hhmm in med.scheduled_times:
        try:
            h, m = map(int, hhmm.split(":"))
            scheduled_dt = datetime.combine(day, dtime(hour=h, minute=m))
            items.append({
                "medication_id": med.id,
                "medication_name": med.name,
                "scheduled_time": scheduled_dt,
                "dosage": med.dosage,
                "frequency": med.frequency,
                "instructions": med.instructions
            })
        except Exception:
            continue
    return items


def get_today_schedule(db: Session, patient_id: int, target_date: date = None) -> list:
    """Get today's medication schedule for a patient"""
    target_date = target_date or date.today()
    
    # Get all active medications for this patient
    meds = db.query(models.Medication).filter(
        models.Medication.patient_id == patient_id,
        models.Medication.active == True
    ).all()
    
    items = []
    now = datetime.now()
    
    for med in meds:
        for schedule_item in _build_schedule_items_for_day(med, target_date):
            # Check if there's a log for this scheduled dose
            log = db.query(models.MedicationLog).filter(
                models.MedicationLog.medication_id == schedule_item["medication_id"],
                models.MedicationLog.patient_id == patient_id,
                models.MedicationLog.scheduled_time == schedule_item["scheduled_time"]
            ).first()
            
            # Determine status
            if log:
                status = log.status.value
                taken_time = log.taken_time
                log_id = log.id
            else:
                # Auto-mark as missed if > 1 hour past scheduled time
                if now > schedule_item["scheduled_time"] + timedelta(hours=1):
                    status = "missed"
                else:
                    status = "pending"
                taken_time = None
                log_id = None
            
            items.append(schemas.TodayScheduleItem(
                medication_id=schedule_item["medication_id"],
                medication_name=schedule_item["medication_name"],
                scheduled_time=schedule_item["scheduled_time"],
                dosage=schedule_item["dosage"],
                frequency=schedule_item["frequency"],
                instructions=schedule_item["instructions"],
                status=status,
                taken_time=taken_time,
                log_id=log_id
            ))
    
    # Sort by scheduled time
    items.sort(key=lambda x: x.scheduled_time)
    return items


def mark_dose(db: Session, patient_id: int, req: schemas.MarkDoseRequest) -> models.MedicationLog:
    """Mark a dose as taken or missed"""
    # Verify medication belongs to patient
    med = db.query(models.Medication).filter(
        models.Medication.id == req.medication_id
    ).first()
    
    if not med or med.patient_id != patient_id:
        raise ValueError("Medication not found for this patient")
    
    # Find or create log entry
    log = db.query(models.MedicationLog).filter(
        models.MedicationLog.medication_id == req.medication_id,
        models.MedicationLog.patient_id == patient_id,
        models.MedicationLog.scheduled_time == req.scheduled_time
    ).first()
    
    now = datetime.now()
    
    if not log:
        # Create new log
        log = models.MedicationLog(
            medication_id=req.medication_id,
            patient_id=patient_id,
            scheduled_time=req.scheduled_time,
            status=models.DoseStatus(req.status),
            taken_time=now if req.status == "taken" else None,
            notes=req.notes
        )
        db.add(log)
    else:
        # Update existing log
        log.status = models.DoseStatus(req.status)
        log.taken_time = now if req.status == "taken" else None
        log.notes = req.notes
        log.updated_at = now
    
    db.commit()
    db.refresh(log)
    return log


def adherence_summary(db: Session, patient_id: int, days: int = 7) -> schemas.AdherenceSummary:
    """Calculate adherence summary for a patient over specified days"""
    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)
    
    # Get patient info
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not patient:
        raise ValueError("Patient not found")
    
    # Build expected schedule count
    meds = db.query(models.Medication).filter(
        models.Medication.patient_id == patient_id,
        models.Medication.active == True
    ).all()
    
    total_expected = 0
    for day_offset in range(days):
        current_day = start_date + timedelta(days=day_offset)
        for med in meds:
            total_expected += len(_build_schedule_items_for_day(med, current_day))
    
    # Get actual logs
    logs = db.query(models.MedicationLog).filter(
        models.MedicationLog.patient_id == patient_id,
        models.MedicationLog.scheduled_time >= datetime.combine(start_date, dtime.min),
        models.MedicationLog.scheduled_time <= datetime.combine(end_date, dtime.max)
    ).all()
    
    taken = sum(1 for log in logs if log.status == models.DoseStatus.taken)
    missed = sum(1 for log in logs if log.status == models.DoseStatus.missed)
    pending = max(total_expected - taken - missed, 0)
    
    # Calculate adherence rate
    adherence_rate = (taken / total_expected * 100) if total_expected > 0 else 0.0
    
    return schemas.AdherenceSummary(
        patient_id=patient_id,
        patient_name=patient.name,
        days=days,
        total_doses=total_expected,
        taken=taken,
        missed=missed,
        pending=pending,
        adherence_rate=round(adherence_rate, 1)
    )
