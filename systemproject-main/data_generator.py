import random
import numpy as np
from models import Patient, Severity

def generate_patient_data(num_patients, arrival_rate_lambda=0.5, avg_service_time=10, severity_dist=(0.5, 0.3, 0.2)):
    """
    Generates a list of patients using Poisson Process for arrivals.
    arrival_rate_lambda: patients per unit time (e.g., minutes)
    avg_service_time: mean of service time distribution
    severity_dist: (Low, Medium, High) probabilities
    """
    patients = []
    current_time = 0
    
    # Inter-arrival times follow Exponential distribution for a Poisson process
    inter_arrival_times = np.random.exponential(1.0 / arrival_rate_lambda, num_patients)
    
    for i in range(num_patients):
        current_time += inter_arrival_times[i]
        
        # Determine severity based on distribution
        r = random.random()
        if r < severity_dist[0]:
            sev = Severity.LOW
        elif r < severity_dist[0] + severity_dist[1]:
            sev = Severity.MEDIUM
        else:
            sev = Severity.HIGH
            
        # Service time: Normal distribution depending on severity
        if sev == Severity.LOW:
            avg_service = 5
        elif sev == Severity.MEDIUM:
            avg_service = 15
        else:
            avg_service = 30
            
        service_time = max(1, np.random.normal(avg_service, avg_service * 0.3))
        
        # Heart rate: 60-100 is normal, outside is abnormal
        # Higher severity patients more likely to have abnormal HR
        if sev == Severity.HIGH:
            heart_rate = random.choice([random.randint(40, 59), random.randint(101, 140)])
        else:
            heart_rate = random.randint(60, 100)
            
        patients.append(Patient(
            patient_id=i+1,
            arrival_time=current_time,
            severity=sev,
            service_time=service_time,
            heart_rate=heart_rate
        ))
        
    return patients
