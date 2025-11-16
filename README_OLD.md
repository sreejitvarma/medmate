# MedMate API

A comprehensive medication management system built with FastAPI for caregivers to manage patients and their medications, with secure patient login for viewing health information.

## Features

- 🔐 **Dual Authentication System** - Separate login flows for caregivers and patients
- �‍⚕️ **Caregiver Portal** - Full CRUD operations for patients and medications
- 🏥 **Patient Portal** - Secure access for patients to view their own information
- 👥 **User Management** - Caregiver accounts with role-based access
- 💊 **Medication Tracking** - Complete medication management per patient
- 🔒 **Authorization** - Fine-grained access control for both user types
- 📚 **Auto-generated API Docs** - Interactive documentation at `/docs`
- 🎨 **Modern Frontend** - Vue.js SPA with separate dashboards for each user type

## Project Structure

```
medmate/
├── project.py              # Main FastAPI application
├── database.py             # Database configuration
├── models.py               # SQLAlchemy models
├── schemas.py              # Pydantic schemas
├── crud.py                 # Database operations
├── auth.py                 # Authentication & authorization
├── routers/
│   ├── users.py           # Caregiver auth endpoints
│   ├── patients.py        # Patient CRUD endpoints
│   ├── medications.py     # Medication CRUD endpoints
│   └── patient_auth.py    # Patient login endpoints
├── init_db.py             # Database initialization script
├── migrate_patients.py    # Migration script for patient credentials
├── test_system.py         # System testing script
├── medmate-frontend.html  # Vue.js SPA frontend
├── requirements.txt       # Python dependencies
└── COMPLETE_PATIENT_SYSTEM_GUIDE.md  # Detailed system guide
```

## Setup Instructions

### 1. Install PostgreSQL

Make sure PostgreSQL is installed and running on your system.

### 2. Create Database

```bash
psql postgres
CREATE DATABASE medmate;
\q
```

### 3. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Initialize Database

```bash
python init_db.py
```

This will create all necessary tables (users, patients, medications).

### 5. Run the Application

```bash
uvicorn project:app --reload
```

The API will be available at `http://localhost:8000`

### 6. Open the Frontend

Open `medmate-frontend.html` in your browser or use:
```bash
open medmate-frontend.html  # macOS
```

The frontend provides an intuitive interface for both caregivers and patients.

## Quick Start Guide

### For Caregivers

1. **Register**: Open the frontend and click "Register" to create a caregiver account
2. **Login**: Use the caregiver login (default selection)
3. **Add Patients**: Create patients with email and password for their login
4. **Manage Medications**: Add and manage medications for each patient

### For Patients

1. **Get Credentials**: Your caregiver will provide your email and password
2. **Login**: Select "Patient" login type and enter your credentials
3. **View Info**: See your profile and all prescribed medications

## Testing the System

Run the automated test script:
```bash
python3 test_system.py
```

This will:
- Test caregiver registration and login
- Create a test patient with credentials
- Test patient login
- Verify all endpoints work correctly

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Caregiver Authentication
- `POST /auth/register` - Register a new caregiver
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current caregiver info

### Patient Authentication
- `POST /patient-auth/login` - Patient login
- `GET /patient-auth/me` - Get patient profile
- `GET /patient-auth/my-medications` - Get patient's medications

### Patients (Caregiver Only)
- `POST /patients/` - Create a new patient (with optional login credentials)
- `GET /patients/` - List all patients for current caregiver
- `GET /patients/{id}` - Get patient details with medications
- `PUT /patients/{id}` - Update patient information
- `DELETE /patients/{id}` - Delete patient

### Medications (Caregiver Only)
- `POST /medications/` - Create a new medication
- `GET /medications/` - List all medications for current caregiver
- `GET /medications/patient/{patient_id}` - List medications for a patient
- `GET /medications/{id}` - Get medication details
- `PUT /medications/{id}` - Update medication
- `DELETE /medications/{id}` - Delete medication

## Usage Example

### 1. Register a new user
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "caregiver@example.com",
    "password": "secure123",
    "full_name": "John Doe"
  }'
```

### 2. Login to get token
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=caregiver@example.com&password=secure123"
```

### 3. Create a patient (use token from step 2)
```bash
curl -X POST "http://localhost:8000/patients/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "age": 75,
    "email": "jane.patient@example.com",
    "password": "patient123",
    "medical_history": "Diabetes, Hypertension",
    "contact_info": "555-1234"
  }'
```

### 4. Patient login (patient can now login)
```bash
curl -X POST "http://localhost:8000/patient-auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=jane.patient@example.com&password=patient123"
```

### 5. View patient medications
```bash
curl -X GET "http://localhost:8000/patient-auth/my-medications" \
  -H "Authorization: Bearer PATIENT_TOKEN_HERE"
```

## Documentation

For detailed information about the patient login system, see:
- **[COMPLETE_PATIENT_SYSTEM_GUIDE.md](COMPLETE_PATIENT_SYSTEM_GUIDE.md)** - Complete guide to the dual-user system
- **[PATIENT_LOGIN_GUIDE.md](PATIENT_LOGIN_GUIDE.md)** - Original patient login implementation notes
- **[API_REFERENCE.md](API_REFERENCE.md)** - Complete API reference
- **[FRONTEND_GUIDE.md](FRONTEND_GUIDE.md)** - Frontend usage guide

## Security Notes

⚠️ **Important**: Change the `SECRET_KEY` in `auth.py` before deploying to production!

```python
SECRET_KEY = "your-secret-key-change-this-in-production"
```

Generate a secure key:
```bash
openssl rand -hex 32
```

## Database Configuration

The database URL is configured in `database.py`:

```python
DATABASE_URL = "postgresql+psycopg2://localhost:5432/medmate"
```

Modify this if your PostgreSQL setup is different.

## CORS Configuration

CORS is configured in `project.py` to allow requests from common frontend development servers. Modify the `origins` list for your specific needs:

```python
origins = [
    "http://localhost:3000",  # React
    "http://localhost:5173",  # Vite
    # Add your frontend URLs here
]
```

## Development

### Running in Development Mode

```bash
uvicorn project:app --reload --host 0.0.0.0 --port 8000
```

### Testing with Swagger UI

Navigate to http://localhost:8000/docs and use the "Authorize" button to add your JWT token for testing authenticated endpoints.

## License

MIT
