import heapq
from models import Doctor, Severity

class HospitalSimulation:
    def __init__(self, patients, num_doctors, strategy="FIFO", ui_callback=None, do_anim=True):
        self.initial_patients = patients # Original list
        self.num_doctors = num_doctors
        self.strategy = strategy
        self.ui_callback = ui_callback
        self.do_anim = do_anim
        self.current_time = 0
        self.queue = [] # Queue for patients waiting
        self.doctors = [Doctor(i) for i in range(num_doctors)]
        self.processed_patients = []
        self.max_queue_length = 0
        self.queue_history = [(0, 0)]

    def run(self):
        # Create a copy of patients to work with
        arrival_queue = sorted(self.initial_patients, key=lambda x: x.arrival_time)
        next_patient_idx = 0
        total_patients = len(arrival_queue)
        
        while len(self.processed_patients) < total_patients:
            # 1. Update doctor statuses
            for doctor in self.doctors:
                if doctor.update_status(self.current_time):
                    pass # Doctor just became free

            # 2. Add patients arriving at this time
            while next_patient_idx < total_patients and arrival_queue[next_patient_idx].arrival_time <= self.current_time:
                p = arrival_queue[next_patient_idx]
                
                # Handling queue based on strategy
                if self.strategy == "FIFO":
                    self.queue.append(p)
                elif self.strategy == "Priority":
                    # Severity-based priority (High priority first)
                    # Use negative severity for max-heap behavior in heapq
                    heapq.heappush(self.queue, (-p.severity, p.arrival_time, p))
                elif self.strategy == "Smart":
                    # Smart dynamic priority
                    priority = p.get_dynamic_priority()
                    heapq.heappush(self.queue, (-priority, p.arrival_time, p))
                
                next_patient_idx += 1

            # Smart Strategy: Dynamic Doctor Allocation
            if self.strategy == "Smart":
                current_q_len = len(self.queue)
                # If queue is too long, temporarily add "emergency" doctors (surge capacity)
                # Logic: for every 20 patients in queue beyond 20, add a virtual doctor
                surge_needed = max(0, (current_q_len - 20) // 10)
                if surge_needed > 0 and len(self.doctors) < self.num_doctors + 5: # Limit surge
                    new_doc_id = len(self.doctors)
                    print(f"[Surge Capacity Activated] Adding emergency doctor {new_doc_id} at time {self.current_time:.2f}")
                    self.doctors.append(Doctor(new_doc_id))

            self.max_queue_length = max(self.max_queue_length, len(self.queue))

            # 3. Assign patients to free doctors
            for doctor in self.doctors:
                if not doctor.is_busy and self.queue:
                    if self.strategy == "FIFO":
                        patient = self.queue.pop(0)
                    else:
                        # Priority and Smart use heap
                        _, _, patient = heapq.heappop(self.queue)
                    
                    doctor.assign_patient(patient, self.current_time)
                    self.processed_patients.append(patient)

            if self.ui_callback:
                processed_count = len(self.processed_patients)
                should_update = self.do_anim or (processed_count % 100 == 0)
                
                if should_update:
                    if self.do_anim:
                        import time
                        time.sleep(0.015) # Small delay for animation
                        
                    docs_status = [{"id": d.id, "busy": d.is_busy, "patient_sev": d.current_patient.severity.name if d.current_patient else None} for d in self.doctors]
                    queue_sevs = [item[2].severity.name if isinstance(item, tuple) else item.severity.name for item in self.queue]
                    
                    self.ui_callback(self.current_time, queue_sevs, docs_status, processed_count)

            # 4. Advance time
            # Find next event time to jump efficiently
            event_times = []
            if next_patient_idx < total_patients:
                event_times.append(arrival_queue[next_patient_idx].arrival_time)
            
            for doctor in self.doctors:
                if doctor.is_busy:
                    event_times.append(doctor.busy_until)
            
            if event_times:
                next_event = min(event_times)
                # Jump directly to the next event to preserve true discrete event simulation
                self.queue_history.append((self.current_time, len(self.queue)))
                self.current_time = next_event
            else:
                # No more events? (Should not happen until done)
                self.queue_history.append((self.current_time, len(self.queue)))
                self.current_time += 1

        return self.get_results()

    def get_results(self):
        total_wait = sum(p.wait_time for p in self.processed_patients)
        critical_patients = [p for p in self.processed_patients if p.severity == Severity.HIGH]
        critical_wait = sum(p.wait_time for p in critical_patients) if critical_patients else 0
        
        avg_wait = total_wait / len(self.processed_patients)
        avg_critical_wait = critical_wait / len(critical_patients) if critical_patients else 0
        
        safe_time = max(self.current_time, 1)
        utilization = sum(d.total_busy_time for d in self.doctors) / (len(self.doctors) * safe_time)
        throughput = len(self.processed_patients) / self.current_time

        return {
            "strategy": self.strategy,
            "avg_wait": avg_wait,
            "avg_critical_wait": avg_critical_wait,
            "max_queue": self.max_queue_length,
            "utilization": min(1.0, utilization),
            "throughput": throughput,
            "total_time": self.current_time,
            "patients": self.processed_patients,
            "queue_history": self.queue_history
        }
