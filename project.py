# in project.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import users, patients, medications, patient_auth

app = FastAPI(
    title="MedMate API",
    description="Backend API for MedMate - A medication management system for caregivers",
    version="1.0.0",
)

# CORS configuration - Allow React dev server and all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000", "*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include routers
app.include_router(users.router)
app.include_router(patient_auth.router)
app.include_router(patients.router)
app.include_router(medications.router)


@app.get("/", tags=["Root"])
def root():
    """
    Root endpoint - confirms the API is running.
    """
    return {
        "message": "MedMate backend running!",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/ping", tags=["Health"])
def ping():
    """
    Health check endpoint.
    """
    return {"status": "ok"}
