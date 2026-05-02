import random
from enum import IntEnum

class Severity(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

class Patient:
    def __init__(self, patient_id, arrival_time, severity, service_time, heart_rate):
        self.id = patient_id
        self.arrival_time = arrival_time
        self.severity = severity  # Severity Enum
        self.service_time = service_time
        self.heart_rate = heart_rate
        
        # Performance tracking
        self.waiting_start_time = arrival_time
        self.service_start_time = None
        self.finish_time = None
        self.wait_time = 0
        self.total_time_in_hospital = 0

    def get_dynamic_priority(self):
        """
        Calculates static base priority for the Smart System that acts as dynamic.
        Using (- arrival_time) gives older patients mathematical priority automatically.
        """
        hr_factor = 2 if (self.heart_rate < 60 or self.heart_rate > 100) else 0 # Abnormal heart rate boost
        return self.severity * 10 - self.arrival_time * 0.1 + hr_factor

    def __lt__(self, other):
        if self.arrival_time == other.arrival_time:
            return self.id < other.id
        return self.arrival_time < other.arrival_time

    def __repr__(self):
        return f"Patient(id={self.id}, sev={self.severity.name}, arr={self.arrival_time:.2f})"

class Doctor:
    def __init__(self, doctor_id):
        self.id = doctor_id
        self.is_busy = False
        self.busy_until = 0
        self.total_busy_time = 0
        self.patients_served = 0
        self.current_patient = None

    def assign_patient(self, patient, current_time):
        self.is_busy = True
        self.current_patient = patient
        self.busy_until = current_time + patient.service_time
        self.total_busy_time += patient.service_time
        self.patients_served += 1
        
        patient.service_start_time = current_time
        patient.wait_time = current_time - patient.arrival_time
        patient.finish_time = self.busy_until
        patient.total_time_in_hospital = patient.wait_time + patient.service_time

    def update_status(self, current_time):
        if self.is_busy and current_time >= self.busy_until:
            self.is_busy = False
            self.current_patient = None
            return True # Finished a patient
        return False
