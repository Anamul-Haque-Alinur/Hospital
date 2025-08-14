#!/usr/bin/env python3
"""
Hospital Management System Backend API Tests
Tests all backend APIs with realistic data and proper error handling
"""

import requests
import json
from datetime import datetime, date
import uuid
import sys

# Get backend URL from environment
BACKEND_URL = "https://hospital-manager-9.preview.emergentagent.com/api"

class HospitalAPITester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.session = requests.Session()
        self.test_results = {
            "passed": 0,
            "failed": 0,
            "errors": []
        }
        
        # Store created IDs for cleanup and cross-referencing
        self.created_patients = []
        self.created_doctors = []
        self.created_appointments = []
        self.created_medical_records = []

    def log_result(self, test_name, success, message="", response=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if message:
            print(f"   {message}")
        if response and not success:
            print(f"   Response: {response.status_code} - {response.text[:200]}")
        
        if success:
            self.test_results["passed"] += 1
        else:
            self.test_results["failed"] += 1
            self.test_results["errors"].append(f"{test_name}: {message}")
        print()

    def test_patient_management(self):
        """Test Patient Management APIs"""
        print("=== TESTING PATIENT MANAGEMENT APIs ===")
        
        # Test 1: Create Patient
        patient_data = {
            "name": "Sarah Johnson",
            "email": "sarah.johnson@email.com",
            "phone": "+1-555-0123",
            "date_of_birth": "1985-03-15",
            "gender": "Female",
            "address": "123 Main Street, Springfield, IL 62701",
            "emergency_contact": "John Johnson - +1-555-0124 (Husband)",
            "medical_history": "No known allergies. Previous surgery: Appendectomy (2010)"
        }
        
        try:
            response = self.session.post(f"{self.base_url}/patients", json=patient_data)
            if response.status_code == 200:
                patient = response.json()
                self.created_patients.append(patient["id"])
                self.log_result("Create Patient", True, f"Created patient with ID: {patient['id']}")
            else:
                self.log_result("Create Patient", False, "Failed to create patient", response)
                return
        except Exception as e:
            self.log_result("Create Patient", False, f"Exception: {str(e)}")
            return

        # Test 2: Get All Patients
        try:
            response = self.session.get(f"{self.base_url}/patients")
            if response.status_code == 200:
                patients = response.json()
                self.log_result("Get All Patients", True, f"Retrieved {len(patients)} patients")
            else:
                self.log_result("Get All Patients", False, "Failed to get patients", response)
        except Exception as e:
            self.log_result("Get All Patients", False, f"Exception: {str(e)}")

        # Test 3: Get Specific Patient
        if self.created_patients:
            try:
                patient_id = self.created_patients[0]
                response = self.session.get(f"{self.base_url}/patients/{patient_id}")
                if response.status_code == 200:
                    patient = response.json()
                    self.log_result("Get Specific Patient", True, f"Retrieved patient: {patient['name']}")
                else:
                    self.log_result("Get Specific Patient", False, "Failed to get specific patient", response)
            except Exception as e:
                self.log_result("Get Specific Patient", False, f"Exception: {str(e)}")

        # Test 4: Get Non-existent Patient (Error Handling)
        try:
            fake_id = str(uuid.uuid4())
            response = self.session.get(f"{self.base_url}/patients/{fake_id}")
            if response.status_code == 404:
                self.log_result("Get Non-existent Patient", True, "Correctly returned 404 for non-existent patient")
            else:
                self.log_result("Get Non-existent Patient", False, "Should return 404 for non-existent patient", response)
        except Exception as e:
            self.log_result("Get Non-existent Patient", False, f"Exception: {str(e)}")

    def test_doctor_management(self):
        """Test Doctor Management APIs"""
        print("=== TESTING DOCTOR MANAGEMENT APIs ===")
        
        # Test 1: Create Doctor
        doctor_data = {
            "name": "Dr. Michael Chen",
            "email": "dr.chen@hospital.com",
            "phone": "+1-555-0200",
            "specialization": "Cardiology",
            "qualification": "MD, FACC - Harvard Medical School",
            "experience_years": 12,
            "availability_schedule": ["Monday", "Tuesday", "Wednesday", "Friday"],
            "consultation_fee": 250.00
        }
        
        try:
            response = self.session.post(f"{self.base_url}/doctors", json=doctor_data)
            if response.status_code == 200:
                doctor = response.json()
                self.created_doctors.append(doctor["id"])
                self.log_result("Create Doctor", True, f"Created doctor with ID: {doctor['id']}")
            else:
                self.log_result("Create Doctor", False, "Failed to create doctor", response)
                return
        except Exception as e:
            self.log_result("Create Doctor", False, f"Exception: {str(e)}")
            return

        # Test 2: Get All Doctors
        try:
            response = self.session.get(f"{self.base_url}/doctors")
            if response.status_code == 200:
                doctors = response.json()
                self.log_result("Get All Doctors", True, f"Retrieved {len(doctors)} doctors")
            else:
                self.log_result("Get All Doctors", False, "Failed to get doctors", response)
        except Exception as e:
            self.log_result("Get All Doctors", False, f"Exception: {str(e)}")

        # Test 3: Get Specific Doctor
        if self.created_doctors:
            try:
                doctor_id = self.created_doctors[0]
                response = self.session.get(f"{self.base_url}/doctors/{doctor_id}")
                if response.status_code == 200:
                    doctor = response.json()
                    self.log_result("Get Specific Doctor", True, f"Retrieved doctor: {doctor['name']}")
                else:
                    self.log_result("Get Specific Doctor", False, "Failed to get specific doctor", response)
            except Exception as e:
                self.log_result("Get Specific Doctor", False, f"Exception: {str(e)}")

        # Test 4: Get Non-existent Doctor (Error Handling)
        try:
            fake_id = str(uuid.uuid4())
            response = self.session.get(f"{self.base_url}/doctors/{fake_id}")
            if response.status_code == 404:
                self.log_result("Get Non-existent Doctor", True, "Correctly returned 404 for non-existent doctor")
            else:
                self.log_result("Get Non-existent Doctor", False, "Should return 404 for non-existent doctor", response)
        except Exception as e:
            self.log_result("Get Non-existent Doctor", False, f"Exception: {str(e)}")

    def test_appointment_system(self):
        """Test Appointment System APIs"""
        print("=== TESTING APPOINTMENT SYSTEM APIs ===")
        
        if not self.created_patients or not self.created_doctors:
            self.log_result("Appointment System Setup", False, "Need patients and doctors to test appointments")
            return

        # Test 1: Create Appointment
        appointment_data = {
            "patient_id": self.created_patients[0],
            "doctor_id": self.created_doctors[0],
            "appointment_date": "2024-02-15",
            "appointment_time": "10:30",
            "notes": "Regular checkup - patient reports chest discomfort"
        }
        
        try:
            response = self.session.post(f"{self.base_url}/appointments", json=appointment_data)
            if response.status_code == 200:
                appointment = response.json()
                self.created_appointments.append(appointment["id"])
                self.log_result("Create Appointment", True, f"Created appointment with ID: {appointment['id']}")
            else:
                self.log_result("Create Appointment", False, "Failed to create appointment", response)
                return
        except Exception as e:
            self.log_result("Create Appointment", False, f"Exception: {str(e)}")
            return

        # Test 2: Get All Appointments
        try:
            response = self.session.get(f"{self.base_url}/appointments")
            if response.status_code == 200:
                appointments = response.json()
                self.log_result("Get All Appointments", True, f"Retrieved {len(appointments)} appointments")
            else:
                self.log_result("Get All Appointments", False, "Failed to get appointments", response)
        except Exception as e:
            self.log_result("Get All Appointments", False, f"Exception: {str(e)}")

        # Test 3: Get Patient Appointments
        try:
            patient_id = self.created_patients[0]
            response = self.session.get(f"{self.base_url}/appointments/patient/{patient_id}")
            if response.status_code == 200:
                appointments = response.json()
                self.log_result("Get Patient Appointments", True, f"Retrieved {len(appointments)} appointments for patient")
            else:
                self.log_result("Get Patient Appointments", False, "Failed to get patient appointments", response)
        except Exception as e:
            self.log_result("Get Patient Appointments", False, f"Exception: {str(e)}")

        # Test 4: Get Doctor Appointments
        try:
            doctor_id = self.created_doctors[0]
            response = self.session.get(f"{self.base_url}/appointments/doctor/{doctor_id}")
            if response.status_code == 200:
                appointments = response.json()
                self.log_result("Get Doctor Appointments", True, f"Retrieved {len(appointments)} appointments for doctor")
            else:
                self.log_result("Get Doctor Appointments", False, "Failed to get doctor appointments", response)
        except Exception as e:
            self.log_result("Get Doctor Appointments", False, f"Exception: {str(e)}")

        # Test 5: Update Appointment Status
        if self.created_appointments:
            try:
                appointment_id = self.created_appointments[0]
                response = self.session.put(f"{self.base_url}/appointments/{appointment_id}?status=completed")
                if response.status_code == 200:
                    self.log_result("Update Appointment Status", True, "Successfully updated appointment status to completed")
                else:
                    self.log_result("Update Appointment Status", False, "Failed to update appointment status", response)
            except Exception as e:
                self.log_result("Update Appointment Status", False, f"Exception: {str(e)}")

        # Test 6: Create Appointment with Invalid Patient ID (Error Handling)
        try:
            invalid_appointment = {
                "patient_id": str(uuid.uuid4()),
                "doctor_id": self.created_doctors[0],
                "appointment_date": "2024-02-16",
                "appointment_time": "14:00",
                "notes": "Test appointment"
            }
            response = self.session.post(f"{self.base_url}/appointments", json=invalid_appointment)
            if response.status_code == 404:
                self.log_result("Create Appointment with Invalid Patient", True, "Correctly returned 404 for invalid patient ID")
            else:
                self.log_result("Create Appointment with Invalid Patient", False, "Should return 404 for invalid patient ID", response)
        except Exception as e:
            self.log_result("Create Appointment with Invalid Patient", False, f"Exception: {str(e)}")

    def test_medical_records(self):
        """Test Medical Records APIs"""
        print("=== TESTING MEDICAL RECORDS APIs ===")
        
        if not self.created_patients or not self.created_doctors:
            self.log_result("Medical Records Setup", False, "Need patients and doctors to test medical records")
            return

        # Test 1: Create Medical Record
        record_data = {
            "patient_id": self.created_patients[0],
            "doctor_id": self.created_doctors[0],
            "visit_date": "2024-02-15",
            "diagnosis": "Mild hypertension, stress-related chest discomfort",
            "prescription": "Lisinopril 10mg daily, stress management techniques",
            "notes": "Patient advised to monitor blood pressure daily. Follow-up in 4 weeks. Lifestyle modifications discussed."
        }
        
        try:
            response = self.session.post(f"{self.base_url}/medical-records", json=record_data)
            if response.status_code == 200:
                record = response.json()
                self.created_medical_records.append(record["id"])
                self.log_result("Create Medical Record", True, f"Created medical record with ID: {record['id']}")
            else:
                self.log_result("Create Medical Record", False, "Failed to create medical record", response)
                return
        except Exception as e:
            self.log_result("Create Medical Record", False, f"Exception: {str(e)}")
            return

        # Test 2: Get Patient Medical Records
        try:
            patient_id = self.created_patients[0]
            response = self.session.get(f"{self.base_url}/medical-records/patient/{patient_id}")
            if response.status_code == 200:
                records = response.json()
                self.log_result("Get Patient Medical Records", True, f"Retrieved {len(records)} medical records for patient")
            else:
                self.log_result("Get Patient Medical Records", False, "Failed to get patient medical records", response)
        except Exception as e:
            self.log_result("Get Patient Medical Records", False, f"Exception: {str(e)}")

    def test_dashboard_stats(self):
        """Test Dashboard Stats API"""
        print("=== TESTING DASHBOARD STATS API ===")
        
        try:
            response = self.session.get(f"{self.base_url}/dashboard/stats")
            if response.status_code == 200:
                stats = response.json()
                required_fields = ["total_patients", "total_doctors", "total_appointments", "pending_appointments"]
                
                if all(field in stats for field in required_fields):
                    self.log_result("Get Dashboard Stats", True, 
                                  f"Retrieved stats - Patients: {stats['total_patients']}, "
                                  f"Doctors: {stats['total_doctors']}, "
                                  f"Appointments: {stats['total_appointments']}, "
                                  f"Pending: {stats['pending_appointments']}")
                else:
                    missing_fields = [field for field in required_fields if field not in stats]
                    self.log_result("Get Dashboard Stats", False, f"Missing required fields: {missing_fields}")
            else:
                self.log_result("Get Dashboard Stats", False, "Failed to get dashboard stats", response)
        except Exception as e:
            self.log_result("Get Dashboard Stats", False, f"Exception: {str(e)}")

    def test_api_root(self):
        """Test API root endpoint"""
        print("=== TESTING API ROOT ===")
        
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_result("API Root", True, f"API root accessible: {data['message']}")
                else:
                    self.log_result("API Root", False, "API root missing message field")
            else:
                self.log_result("API Root", False, "Failed to access API root", response)
        except Exception as e:
            self.log_result("API Root", False, f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all backend API tests"""
        print(f"🏥 Hospital Management System Backend API Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        # Test in logical order
        self.test_api_root()
        self.test_patient_management()
        self.test_doctor_management()
        self.test_appointment_system()
        self.test_medical_records()
        self.test_dashboard_stats()
        
        # Print summary
        print("=" * 60)
        print("🏥 TEST SUMMARY")
        print(f"✅ Passed: {self.test_results['passed']}")
        print(f"❌ Failed: {self.test_results['failed']}")
        print(f"📊 Total: {self.test_results['passed'] + self.test_results['failed']}")
        
        if self.test_results['errors']:
            print("\n❌ FAILED TESTS:")
            for error in self.test_results['errors']:
                print(f"   • {error}")
        
        success_rate = (self.test_results['passed'] / (self.test_results['passed'] + self.test_results['failed'])) * 100
        print(f"\n📈 Success Rate: {success_rate:.1f}%")
        
        return self.test_results['failed'] == 0

if __name__ == "__main__":
    tester = HospitalAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)