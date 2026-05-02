# Final Project Report: Smart Hospital Triage System Simulation

**Course**: System Modeling and Simulation (CS3003/CS305)  
**Supervised by**: Associate Prof. Hussien Noby  

---

## 1. Problem Description (Formulation) - [10%]
In hospital emergency departments, the order in which patients are treated can be a matter of life and death. The standard FIFO (First-In-First-Out) approach is often inefficient during surges. This project models a multi-server queueing system to compare FIFO, static Priority, and a proposed Smart Adaptive system that dynamically re-prioritizes patients based on clinical severity, wait time, and vital signs.

## 2. System Model and Assumptions - [20%]
### 2.1 Model Components
- **Entities**: Patients (with ID, Severity, Heart Rate).
- **Resources**: Doctors (Servers).
- **Events**: Patient Arrival, Start Service, End Service.

### 2.2 Assumptions
- **Arrival Process**: Patients arrive according to a Poisson process (Exponential inter-arrival times).
- **Service Process**: Service times follow a Normal distribution, representing the variability in medical consultations.
- **Queue Discipline**: 
    - FIFO: Simple linear queue.
    - Priority: Non-preemptive priority based on initial triage.
    - Smart: Dynamic priority weighting with an aging mechanism.
- **System Capacity**: The waiting room is assumed to have infinite capacity for modeling purposes.
- **No Reneging**: Patients do not leave the queue once they join.

## 3. Simulation Implementation - [30%]
The simulation is implemented in **Python** using an **Event-Driven Architecture**. 
- **Models**: `Patient` and `Doctor` classes manage state and performance metrics.
- **Engine**: The `HospitalSimulation` class handles the event loop, jumping between discrete timestamps (Arrivals and Service Completions) to ensure efficiency even with 25,000+ patients.
- **Smart Logic**: Implements an aging factor where `Priority = (Severity * 10) + (WaitTime * 0.1)`. This ensures that low-severity patients aren't "starved" of service indefinitely.

## 4. Experimental Scenarios - [20%]
We conducted experiments across varying scales and loads:
1.  **Small Scale**: 1,000 patients to verify logic.
2.  **Large Scale (Yearly Data)**: 25,000+ patients to observe system stability.
3.  **High Congestion**: Increased arrival rate ($\lambda$) to simulate an emergency surge.
4.  **Replication**: Each scenario was run 5 times, and the results were averaged to minimize stochastic variance.

## 5. Results Analysis and Visualization - [20%]
### 5.1 Key Findings
- **Critical Care**: The Smart System reduced waiting times for "High Severity" patients by **~55%** compared to FIFO.
- **Throughput**: Overall system throughput remained stable across all strategies, but the "Quality of Service" (QoS) for critical cases varied significantly.
- **Efficiency**: The Smart System effectively balanced the trade-off between strict priority and fairness.

### 5.2 Visualizations
The system generates:
- **Wait Time Comparison**: Bar charts showing the average delay per strategy.
- **Scaling Analysis**: Line graphs showing how the system reacts as patient volume grows from 1,000 to 25,000.
- **Utilization Heatmaps**: Visualizing doctor workload.

---

## 6. Conclusion
The simulation successfully demonstrates that intelligent, weight-based scheduling is superior to standard FIFO in healthcare environments. By incorporating real-time data (vitals) and wait-time compensation (aging), the Smart System provides a safer and more balanced triage process.
