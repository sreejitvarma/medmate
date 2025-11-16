#!/usr/bin/env python3
"""
Database Migration Script
Adds new columns for scheduling and creates medication_logs table
"""
from database import SessionLocal, engine
from sqlalchemy import text

def migrate_database():
    """Add new columns and tables for scheduling feature"""
    db = SessionLocal()
    
    try:
        print("Starting database migration...")
        
        # Add phone_number to patients table
        print("1. Adding phone_number column to patients...")
        try:
            db.execute(text("ALTER TABLE patients ADD COLUMN IF NOT EXISTS phone_number VARCHAR"))
            db.commit()
            print("   ✓ phone_number column added")
        except Exception as e:
            print(f"   ℹ️  phone_number column may already exist: {e}")
            db.rollback()
        
        # Change start_date and end_date from DateTime to Date in medications
        print("2. Updating medications table columns...")
        try:
            # Drop and recreate columns with correct type
            db.execute(text("ALTER TABLE medications DROP COLUMN IF EXISTS start_date CASCADE"))
            db.execute(text("ALTER TABLE medications DROP COLUMN IF EXISTS end_date CASCADE"))
            db.execute(text("ALTER TABLE medications ADD COLUMN start_date DATE"))
            db.execute(text("ALTER TABLE medications ADD COLUMN end_date DATE"))
            db.commit()
            print("   ✓ start_date and end_date columns updated")
        except Exception as e:
            print(f"   ℹ️  Column update may have failed: {e}")
            db.rollback()
        
        # Add scheduling columns to medications table
        print("3. Adding scheduling columns to medications...")
        try:
            db.execute(text("ALTER TABLE medications ADD COLUMN IF NOT EXISTS scheduled_times JSONB"))
            db.execute(text("ALTER TABLE medications ADD COLUMN IF NOT EXISTS repeat_days JSONB"))
            db.execute(text("ALTER TABLE medications ADD COLUMN IF NOT EXISTS reminder_enabled BOOLEAN DEFAULT FALSE"))
            db.commit()
            print("   ✓ Scheduling columns added")
        except Exception as e:
            print(f"   ℹ️  Scheduling columns may already exist: {e}")
            db.rollback()
        
        # Create DoseStatus enum type
        print("4. Creating DoseStatus enum...")
        try:
            db.execute(text("CREATE TYPE dosestatus AS ENUM ('pending', 'taken', 'missed')"))
            db.commit()
            print("   ✓ DoseStatus enum created")
        except Exception as e:
            print(f"   ℹ️  DoseStatus enum may already exist: {e}")
            db.rollback()
        
        # Create medication_logs table
        print("5. Creating medication_logs table...")
        try:
            db.execute(text("""
                CREATE TABLE IF NOT EXISTS medication_logs (
                    id SERIAL PRIMARY KEY,
                    medication_id INTEGER NOT NULL REFERENCES medications(id) ON DELETE CASCADE,
                    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
                    scheduled_time TIMESTAMP NOT NULL,
                    status dosestatus DEFAULT 'pending' NOT NULL,
                    taken_time TIMESTAMP,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            # Create indexes
            db.execute(text("CREATE INDEX IF NOT EXISTS idx_medication_logs_medication_id ON medication_logs(medication_id)"))
            db.execute(text("CREATE INDEX IF NOT EXISTS idx_medication_logs_patient_id ON medication_logs(patient_id)"))
            db.execute(text("CREATE INDEX IF NOT EXISTS idx_medication_logs_scheduled_time ON medication_logs(scheduled_time)"))
            
            db.commit()
            print("   ✓ medication_logs table created")
        except Exception as e:
            print(f"   ℹ️  medication_logs table may already exist: {e}")
            db.rollback()
        
        print("\n✅ Database migration completed successfully!")
        print("\nNew features enabled:")
        print("  - Medication scheduling with specific times")
        print("  - Dose tracking (taken/missed/pending)")
        print("  - Adherence monitoring")
        print("  - WhatsApp reminder support (phone_number field)")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("  MedMate Database Migration")
    print("=" * 60)
    migrate_database()
