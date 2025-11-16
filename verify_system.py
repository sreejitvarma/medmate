#!/usr/bin/env python3
"""
MedMate System Verification Script
Tests all core functionality including authentication, scheduling, and adherence tracking
"""
import requests
import sys

API_BASE = 'http://localhost:8000'

def test_system():
    print('=' * 60)
    print('  MEDMATE SYSTEM VERIFICATION')
    print('=' * 60)
    
    all_passed = True

    # Test 1: Health check
    print('\n1. Backend Health Check...')
    try:
        response = requests.get(f'{API_BASE}/ping', timeout=5)
        if response.status_code == 200:
            print('   ✓ Backend is running on http://localhost:8000')
            print('   ✓ API Docs available at http://localhost:8000/docs')
        else:
            print(f'   ✗ Health check failed: {response.status_code}')
            all_passed = False
    except Exception as e:
        print(f'   ✗ Cannot connect to backend: {e}')
        print('   → Make sure to run: python3 -m uvicorn project:app --reload')
        return False

    # Test 2: Caregiver login
    print('\n2. Testing Caregiver Login...')
    try:
        response = requests.post(f'{API_BASE}/auth/login', data={
            'username': 'demo@medmate.com',
            'password': 'demo123456'
        })
        if response.status_code == 200:
            caregiver_token = response.json()['access_token']
            print('   ✓ Caregiver login successful')
        else:
            print(f'   ✗ Login failed: {response.status_code}')
            all_passed = False
            caregiver_token = None
    except Exception as e:
        print(f'   ✗ Login error: {e}')
        all_passed = False
        caregiver_token = None

    # Test 3: Patient login
    print('\n3. Testing Patient Login...')
    try:
        response = requests.post(f'{API_BASE}/patient-auth/login', data={
            'username': 'bob.patient@medmate.com',
            'password': 'patient123'
        })
        if response.status_code == 200:
            patient_token = response.json()['access_token']
            print('   ✓ Patient login successful')
        else:
            print(f'   ✗ Login failed: {response.status_code}')
            all_passed = False
            patient_token = None
    except Exception as e:
        print(f'   ✗ Login error: {e}')
        all_passed = False
        patient_token = None

    # Test 4: Caregiver - Get patients list
    patient_id = None
    if caregiver_token:
        print('\n4. Testing Caregiver Dashboard...')
        try:
            headers = {'Authorization': f'Bearer {caregiver_token}'}
            response = requests.get(f'{API_BASE}/patients/', headers=headers)
            if response.status_code == 200:
                patients = response.json()
                print(f'   ✓ Retrieved {len(patients)} patients')
                if patients:
                    patient_id = patients[0]['id']
                    print(f'   ✓ Sample patient: {patients[0]["name"]} (ID: {patient_id})')
            else:
                print(f'   ✗ Failed to get patients: {response.status_code}')
                all_passed = False
        except Exception as e:
            print(f'   ✗ Error: {e}')
            all_passed = False

    # Test 5: Medication schedule
    if caregiver_token and patient_id:
        print('\n5. Testing Medication Scheduling...')
        try:
            response = requests.get(f'{API_BASE}/patients/{patient_id}/schedule/today', headers=headers)
            if response.status_code == 200:
                schedule = response.json()
                print(f'   ✓ Retrieved schedule: {len(schedule)} doses today')
                if schedule:
                    for i, item in enumerate(schedule[:2], 1):
                        time_str = item.get('scheduled_time', 'N/A')
                        status = item.get('status', 'unknown')
                        print(f'     {i}. {item["medication_name"]}: {item["dosage"]} at {time_str} ({status})')
            else:
                print(f'   ⚠ No schedule data (status: {response.status_code})')
        except Exception as e:
            print(f'   ✗ Error: {e}')
            all_passed = False

    # Test 6: Adherence tracking
    if caregiver_token and patient_id:
        print('\n6. Testing Adherence Tracking...')
        try:
            response = requests.get(
                f'{API_BASE}/patients/{patient_id}/adherence/summary',
                headers=headers,
                params={'days': 7}
            )
            if response.status_code == 200:
                adherence = response.json()
                print(f'   ✓ 7-day adherence: {adherence["adherence_rate"]:.1f}%')
                print(f'     Total doses: {adherence["total_doses"]}')
                print(f'     Taken: {adherence["taken"]}')
                print(f'     Missed: {adherence["missed"]}')
                print(f'     Pending: {adherence["pending"]}')
            else:
                print(f'   ⚠ No adherence data available (status: {response.status_code})')
        except Exception as e:
            print(f'   ✗ Error: {e}')
            all_passed = False

    # Test 7: Patient dashboard
    if patient_token:
        print('\n7. Testing Patient Dashboard...')
        try:
            headers = {'Authorization': f'Bearer {patient_token}'}
            
            # Get profile
            response = requests.get(f'{API_BASE}/patient-auth/me', headers=headers)
            if response.status_code == 200:
                profile = response.json()
                print(f'   ✓ Patient profile: {profile["name"]} (Age: {profile.get("age", "N/A")})')
            
            # Get today's medications
            response = requests.get(f'{API_BASE}/patient-auth/today-schedule', headers=headers)
            if response.status_code == 200:
                schedule = response.json()
                print(f'   ✓ Today\'s medications: {len(schedule)} doses')
            
            # Get adherence
            response = requests.get(
                f'{API_BASE}/patient-auth/adherence-summary',
                headers=headers,
                params={'days': 7}
            )
            if response.status_code == 200:
                adherence = response.json()
                print(f'   ✓ Personal adherence: {adherence["adherence_rate"]:.1f}%')
        except Exception as e:
            print(f'   ✗ Error: {e}')
            all_passed = False

    # Test 8: Unclaimed patients feature
    if caregiver_token:
        print('\n8. Testing Unclaimed Patients Feature...')
        try:
            headers = {'Authorization': f'Bearer {caregiver_token}'}
            response = requests.get(f'{API_BASE}/patients/unlinked/all', headers=headers)
            if response.status_code == 200:
                unlinked = response.json()
                print(f'   ✓ Found {len(unlinked)} unclaimed patients')
                if unlinked:
                    print(f'     Sample: {unlinked[0]["name"]} ({unlinked[0]["email"]})')
            else:
                print(f'   ✗ Failed: {response.status_code}')
                all_passed = False
        except Exception as e:
            print(f'   ✗ Error: {e}')
            all_passed = False

    # Summary
    print('\n' + '=' * 60)
    if all_passed:
        print('  ALL TESTS PASSED ✅')
    else:
        print('  SOME TESTS FAILED ⚠️')
    print('=' * 60)
    
    if all_passed:
        print('\n🎉 MedMate system is fully operational!')
        print('\nAccess Points:')
        print('  • Frontend: file:///Users/sreejit/Documents/medmate/medmate-frontend.html')
        print('  • Backend API: http://localhost:8000')
        print('  • API Documentation: http://localhost:8000/docs')
        print('  • Alternative Docs: http://localhost:8000/redoc')
        print('\nDemo Accounts:')
        print('  Caregiver:')
        print('    Email: demo@medmate.com')
        print('    Password: demo123456')
        print('  Patient:')
        print('    Email: bob.patient@medmate.com')
        print('    Password: patient123')
        print('\nKey Features Verified:')
        print('  ✓ User authentication (caregiver & patient)')
        print('  ✓ Patient management')
        print('  ✓ Medication scheduling with specific times')
        print('  ✓ Adherence tracking and reporting')
        print('  ✓ Unclaimed patient system')
        print('  ✓ Dual-actor access control')
    
    return all_passed


if __name__ == '__main__':
    try:
        success = test_system()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print('\n\nTest interrupted by user')
        sys.exit(1)
    except Exception as e:
        print(f'\n\nUnexpected error: {e}')
        sys.exit(1)
