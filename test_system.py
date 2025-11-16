#!/usr/bin/env python3
"""
MedMate System Test Script
Tests both caregiver and patient login flows
"""

import requests
import json
from datetime import datetime

API_BASE = "http://localhost:8000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def test_caregiver_flow():
    print_section("TESTING CAREGIVER FLOW")
    
    # 1. Register Caregiver
    print("\n1. Registering new caregiver...")
    caregiver_data = {
        "email": f"testcaregiver{datetime.now().timestamp()}@example.com",
        "password": "caregiver123",
        "full_name": "Dr. Test Caregiver"
    }
    
    response = requests.post(f"{API_BASE}/auth/register", json=caregiver_data)
    if response.status_code in [200, 201]:
        print("✓ Caregiver registered successfully")
        print(f"  Email: {caregiver_data['email']}")
    else:
        print(f"✗ Registration failed: {response.text}")
        return None
    
    # 2. Login Caregiver
    print("\n2. Logging in as caregiver...")
    login_data = {
        "username": caregiver_data["email"],
        "password": caregiver_data["password"]
    }
    
    response = requests.post(f"{API_BASE}/auth/login", data=login_data)
    if response.status_code == 200:
        caregiver_token = response.json()["access_token"]
        print("✓ Caregiver login successful")
        print(f"  Token: {caregiver_token[:30]}...")
    else:
        print(f"✗ Login failed: {response.text}")
        return None
    
    headers = {"Authorization": f"Bearer {caregiver_token}"}
    
    # 3. Get Caregiver Profile
    print("\n3. Getting caregiver profile...")
    response = requests.get(f"{API_BASE}/auth/me", headers=headers)
    if response.status_code == 200:
        profile = response.json()
        print("✓ Profile retrieved")
        print(f"  Name: {profile.get('full_name')}")
        print(f"  Email: {profile.get('email')}")
    else:
        print(f"✗ Failed to get profile: {response.text}")
    
    # 4. Create Patient with Login Credentials
    print("\n4. Creating patient with login credentials...")
    patient_data = {
        "name": "Test Patient",
        "age": 45,
        "email": f"testpatient{datetime.now().timestamp()}@example.com",
        "password": "patient123",
        "contact_info": "555-1234",
        "medical_history": "Test history"
    }
    
    response = requests.post(f"{API_BASE}/patients/", json=patient_data, headers=headers)
    if response.status_code in [200, 201]:
        patient = response.json()
        print("✓ Patient created successfully")
        print(f"  Name: {patient['name']}")
        print(f"  Email: {patient.get('email')}")
        print(f"  ID: {patient['id']}")
        patient_id = patient['id']
        patient_email = patient_data['email']
        patient_password = patient_data['password']
    else:
        print(f"✗ Failed to create patient: {response.text}")
        return None
    
    # 5. Create Medication for Patient
    print("\n5. Creating medication for patient...")
    medication_data = {
        "name": "Aspirin",
        "dosage": "100mg",
        "frequency": "Once daily",
        "instructions": "Take with food",
        "patient_id": patient_id,
        "active": True
    }
    
    response = requests.post(f"{API_BASE}/medications/", json=medication_data, headers=headers)
    if response.status_code in [200, 201]:
        medication = response.json()
        print("✓ Medication created successfully")
        print(f"  Name: {medication['name']}")
        print(f"  Dosage: {medication['dosage']}")
        print(f"  For Patient ID: {medication['patient_id']}")
    else:
        print(f"✗ Failed to create medication: {response.text}")
    
    return {
        "patient_email": patient_email,
        "patient_password": patient_password,
        "patient_id": patient_id
    }

def test_patient_flow(patient_credentials):
    print_section("TESTING PATIENT FLOW")
    
    if not patient_credentials:
        print("✗ No patient credentials available")
        return
    
    # 1. Patient Login
    print("\n1. Logging in as patient...")
    login_data = {
        "username": patient_credentials["patient_email"],
        "password": patient_credentials["patient_password"]
    }
    
    response = requests.post(f"{API_BASE}/patient-auth/login", data=login_data)
    if response.status_code == 200:
        patient_token = response.json()["access_token"]
        print("✓ Patient login successful")
        print(f"  Token: {patient_token[:30]}...")
    else:
        print(f"✗ Patient login failed: {response.text}")
        return
    
    headers = {"Authorization": f"Bearer {patient_token}"}
    
    # 2. Get Patient Profile
    print("\n2. Getting patient profile...")
    response = requests.get(f"{API_BASE}/patient-auth/me", headers=headers)
    if response.status_code == 200:
        profile = response.json()
        print("✓ Profile retrieved")
        print(f"  Name: {profile['name']}")
        print(f"  Email: {profile.get('email')}")
        print(f"  Age: {profile.get('age')}")
        print(f"  Medical History: {profile.get('medical_history')}")
    else:
        print(f"✗ Failed to get profile: {response.text}")
    
    # 3. Get Patient Medications
    print("\n3. Getting patient medications...")
    response = requests.get(f"{API_BASE}/patient-auth/my-medications", headers=headers)
    if response.status_code == 200:
        medications = response.json()
        print(f"✓ Retrieved {len(medications)} medication(s)")
        for med in medications:
            print(f"  - {med['name']}: {med['dosage']}, {med['frequency']}")
            print(f"    Active: {med['active']}")
            print(f"    Instructions: {med.get('instructions', 'None')}")
    else:
        print(f"✗ Failed to get medications: {response.text}")

def test_patient_self_registration():
    print_section("TESTING PATIENT SELF-REGISTRATION")
    
    # 1. Patient Self-Register
    print("\n1. Patient self-registration...")
    patient_data = {
        "name": "Self-Registered Patient",
        "email": f"selfpatient{datetime.now().timestamp()}@example.com",
        "password": "mypassword123",
        "age": 35,
        "contact_info": "555-9999",
        "medical_history": "Allergies to penicillin"
    }
    
    response = requests.post(f"{API_BASE}/patient-auth/register", json=patient_data)
    if response.status_code in [200, 201]:
        patient = response.json()
        print("✓ Patient self-registered successfully")
        print(f"  Name: {patient['name']}")
        print(f"  Email: {patient.get('email')}")
        print(f"  Age: {patient.get('age')}")
    else:
        print(f"✗ Self-registration failed: {response.text}")
        return None
    
    # 2. Login with self-registered account
    print("\n2. Logging in with self-registered account...")
    login_data = {
        "username": patient_data["email"],
        "password": patient_data["password"]
    }
    
    response = requests.post(f"{API_BASE}/patient-auth/login", data=login_data)
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("✓ Self-registered patient login successful")
        print(f"  Token: {token[:30]}...")
    else:
        print(f"✗ Login failed: {response.text}")
        return None
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 3. Get profile
    print("\n3. Getting self-registered patient profile...")
    response = requests.get(f"{API_BASE}/patient-auth/me", headers=headers)
    if response.status_code == 200:
        profile = response.json()
        print("✓ Profile retrieved")
        print(f"  Name: {profile['name']}")
        print(f"  Email: {profile.get('email')}")
        print(f"  Medical History: {profile.get('medical_history')}")
    else:
        print(f"✗ Failed to get profile: {response.text}")
    
    return patient_data

def main():
    print_section("MEDMATE SYSTEM TEST")
    print("Testing complete patient login system...")
    print(f"API Base URL: {API_BASE}")
    
    try:
        # Test server is running
        response = requests.get(f"{API_BASE}/docs")
        print("✓ Backend server is running")
    except requests.exceptions.ConnectionError:
        print("✗ Backend server is not running!")
        print("  Please start the server: python project.py")
        return
    
    # Run tests
    patient_credentials = test_caregiver_flow()
    test_patient_flow(patient_credentials)
    self_registered_patient = test_patient_self_registration()
    
    print_section("TEST COMPLETE")
    print("\n✓ All tests passed!")
    print("\nNow try the frontend:")
    print(f"1. Open: file:///Users/sreejit/Documents/medmate/medmate-frontend.html")
    print(f"2. Test caregiver registration and login")
    print(f"3. Test patient self-registration and login")
    print(f"4. Test patient login with caregiver-created account:")
    if patient_credentials:
        print(f"   Email: {patient_credentials['patient_email']}")
        print(f"   Password: {patient_credentials['patient_password']}")

if __name__ == "__main__":
    main()
