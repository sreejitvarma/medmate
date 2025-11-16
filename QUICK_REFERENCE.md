# 📋 MedMate Quick API Reference

One-page reference for all endpoints.

---

## 🔑 Demo Credentials

**Caregiver:** `demo@medmate.com` / `demo123456`  
**Patient:** `bob.patient@medmate.com` / `patient123`

---

## 🔐 Authentication Endpoints

### Caregiver
```http
POST /auth/register
Body: {"email": "user@example.com", "password": "secret123", "full_name": "John Doe"}

POST /auth/login
Body: username=user@example.com&password=secret123

GET /auth/me
Headers: Authorization: Bearer {token}
```

### Patient
```http
POST /patient-auth/register
Body: {"name": "Jane", "email": "jane@example.com", "password": "pass123", "age": 45}

POST /patient-auth/login
Body: username=jane@example.com&password=pass123

GET /patient-auth/me
Headers: Authorization: Bearer {token}
```

---

## 👥 Patient Management (Caregiver)

```http
POST /patients/
Body: {"name": "Alice", "age": 70, "email": "alice@ex.com", "password": "alice123", 
       "phone_number": "+1234567890", "contact_info": "555-1234"}

GET /patients/
Returns: List of caregiver's patients

GET /patients/{id}
Returns: Patient details

PUT /patients/{id}
Body: {"name": "Alice Updated", "age": 71}

DELETE /patients/{id}
Deletes patient and all medications
```

---

## 💊 Medication Management (Caregiver)

### Create Medication with Schedule
```http
POST /medications/
Body: {
  "name": "Aspirin",
  "dosage": "100mg",
  "frequency": "Twice daily",
  "instructions": "Take with food",
  "patient_id": 1,
  "active": true,
  "scheduled_times": ["08:00", "20:00"],
  "repeat_days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
  "start_date": "2025-10-30",
  "end_date": "2026-01-30",
  "reminder_enabled": true
}
```

### Other Operations
```http
GET /medications/
Returns: All medications for caregiver's patients

GET /medications/{id}
Returns: Medication details

PUT /medications/{id}
Body: {"dosage": "150mg", "active": false}

DELETE /medications/{id}
Deletes medication and all logs
```

---

## 📅 Scheduling & Adherence (Patient)

### Get Today's Schedule
```http
GET /patient-auth/today-schedule
Headers: Authorization: Bearer {patient_token}

Returns: [
  {
    "medication_id": 1,
    "medication_name": "Metformin",
    "scheduled_time": "2025-10-30T08:00:00",
    "dosage": "500mg",
    "status": "pending",
    "taken_time": null
  }
]
```

### Mark Dose
```http
POST /patient-auth/mark-dose
Headers: Authorization: Bearer {patient_token}
Body: {
  "medication_id": 1,
  "scheduled_time": "2025-10-30T08:00:00",
  "status": "taken",
  "notes": "Taken with breakfast"
}
```

### Get Adherence Summary
```http
GET /patient-auth/adherence-summary?days=7
Headers: Authorization: Bearer {patient_token}

Returns: {
  "patient_id": 1,
  "patient_name": "Bob Singh",
  "days": 7,
  "total_doses": 14,
  "taken": 12,
  "missed": 2,
  "pending": 0,
  "adherence_rate": 85.7
}
```

---

## 📊 Monitoring (Caregiver)

### View Patient's Schedule
```http
GET /patients/{patient_id}/schedule/today
Headers: Authorization: Bearer {caregiver_token}

Returns: Today's schedule for specific patient
```

### View Patient Adherence
```http
GET /patients/{patient_id}/adherence/summary?days=7
Headers: Authorization: Bearer {caregiver_token}

Returns: {
  "patient_id": 1,
  "patient_name": "Bob Singh",
  "days": 7,
  "total_doses": 14,
  "taken": 12,
  "missed": 2,
  "pending": 0,
  "adherence_rate": 85.7
}
```

---

## 📱 Testing with cURL

### Register & Login
```bash
# Register caregiver
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","full_name":"Test User"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=test123"

# Save token
TOKEN="your_access_token_here"
```

### Create Patient with Medication
```bash
# Create patient
curl -X POST http://localhost:8000/patients/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"John","age":65,"email":"john@ex.com","password":"john123","phone_number":"+1234567890"}'

# Create medication
curl -X POST http://localhost:8000/medications/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name":"Aspirin",
    "dosage":"100mg",
    "frequency":"Once daily",
    "patient_id":1,
    "scheduled_times":["08:00"],
    "repeat_days":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
    "reminder_enabled":true
  }'
```

---

## 🔄 Typical Workflow

### Caregiver Flow
1. Register/Login → Get token
2. Create patient with credentials
3. Create medications with schedules
4. Monitor patient adherence

### Patient Flow
1. Login → Get token
2. View today's schedule
3. Mark doses as taken/missed
4. Check adherence stats

---

## 💡 Pro Tips

- Use `/docs` for interactive API testing
- Tokens expire in 30 minutes
- scheduled_times format: `["HH:MM"]` (24-hour)
- repeat_days: `["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]`
- Phone numbers: E.164 format (`+1234567890`)
- Status automatically changes to "missed" after 1 hour

---

## 🚀 Quick Test Script

```bash
python3 test_system.py
```

This tests:
- ✅ Caregiver registration & login
- ✅ Patient creation
- ✅ Medication creation
- ✅ Patient login
- ✅ Patient self-registration

---

**Full Documentation:** http://localhost:8000/docs
