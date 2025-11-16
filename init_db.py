from database import Base, engine
from models import User, Patient, Medication

print("Creating tables...")
Base.metadata.create_all(bind=engine)
print("Done! Tables created: users, patients, medications")