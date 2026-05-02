# Smart Hospital Triage Simulation: Comprehensive Documentation

## 1. Introduction
The **Smart Hospital Triage Simulation** is a discrete-event simulation model designed to optimize patient flow in Emergency Rooms (ERs). Emergency departments are highly dynamic environments where patient influx is unpredictable, and medical resources (doctors and beds) are strictly limited. The objective of this project is to model the ER environment using advanced queuing theory and statistical distributions to compare traditional queuing strategies against a newly developed "SMART" triage algorithm. By visualizing these processes through a modern Graphical User Interface (GUI), this project provides actionable insights into minimizing patient wait times and maximizing hospital throughput.

---

## 2. Problem Definition
Emergency Rooms constantly face a critical optimization problem: balancing medical urgency with patient fairness. 
- **Stochastic Arrivals:** Patients do not arrive at regular intervals. They arrive in unpredictable waves (surges), causing sudden bottlenecks.
- **Resource Constraints:** The number of available doctors is typically fixed. When the arrival rate ($\lambda$) exceeds the service rate ($\mu$), the queue grows infinitely.
- **The Triage Dilemma:**
  - Using a **First-In, First-Out (FIFO)** system is fair in terms of time, but medically dangerous, as critical patients may die waiting behind non-critical cases.
  - Using a **Strict Priority** system ensures critical patients are treated immediately, but leads to the **Starvation Phenomenon**, where low-severity patients are perpetually pushed to the back of the queue and wait infinitely.

---

## 3. Mathematical Model and its Development
The simulation relies on robust statistical models to generate realistic stochastic data and make intelligent routing decisions.

### 3.1. Stochastic Data Generation
- **Arrival Process:** Modeled using a **Poisson Process**. The inter-arrival times between patients follow an Exponential Distribution:
  $$f(x; \lambda) = \lambda e^{-\lambda x}$$
  Where $\lambda$ (Lambda) is the arrival rate (patients per minute).
- **Service Process:** The time required to treat a patient follows a **Normal Distribution**, parameterized by the patient's severity:
  $$Service\_Time \sim \mathcal{N}(\mu_{sev}, \sigma^2)$$
  *(e.g., Critical: $\mu = 30$ mins, Normal: $\mu = 5$ mins)*

### 3.2. The SMART Algorithm
The SMART system utilizes two primary mathematical mechanisms to solve the triage dilemma:

**A. Dynamic Priority (Aging Formula)**
To prevent starvation, a patient's priority score dynamically increases the longer they wait. 
$$Priority\_Score = (Severity\_Weight) + (Current\_Time - Arrival\_Time)$$
This ensures that a low-severity patient who has waited for hours will eventually surpass a newly arrived higher-severity patient.

**B. Dynamic Surge Capacity**
The system continuously monitors the queue length $Q(t)$. If $Q(t)$ exceeds a critical threshold, the system automatically allocates "Surge Doctors".
$$Active\_Doctors = Base\_Doctors + \min\left(Max\_Surge, \lfloor \frac{Q(t)}{10} \rfloor \right)$$

---

## 4. Simulation Table (Trace Table)
Below is a conceptual simulation trace table demonstrating how events are processed chronologically in the system.

| Patient ID | Arrival Time | Severity | Service Duration | Start Time | Finish Time | Wait Time | Doctor ID |
|------------|--------------|----------|------------------|------------|-------------|-----------|-----------|
| P1         | 0.00         | LOW      | 5.2 mins         | 0.00       | 5.20        | 0.00      | Doc 0     |
| P2         | 1.50         | HIGH     | 28.5 mins        | 1.50       | 30.00       | 0.00      | Doc 1     |
| P3         | 2.10         | MEDIUM   | 14.3 mins        | 2.10       | 16.40       | 0.00      | Doc 2     |
| P4         | 2.50         | LOW      | 4.8 mins         | 5.20       | 10.00       | 2.70      | Doc 0     |
| P5         | 2.80         | HIGH     | 32.1 mins        | 2.80       | 34.90       | 0.00      | Doc 3     |

*Note: P4 arrived at 2.50 but had to wait until Doc 0 finished with P1 at 5.20.*

---

## 5. Experiments with Parameters
To rigorously evaluate the system, we conduct experiments by manipulating specific variables:
- **Patient Count ($N$):** Ranging from 500 to 50,000 to test long-term stability.
- **Arrival Rate ($\lambda$):** 
  - $\lambda = 0.1$: Low traffic (Quiet shift).
  - $\lambda = 0.5$: Normal operational load.
  - $\lambda = 2.0$: Mass casualty event (Extreme stress test).
- **Base Doctor Count:** Testing under-staffed vs. adequately staffed scenarios (e.g., 3 vs. 10 doctors).

By running the system through **FIFO**, **Priority**, and **SMART** strategies under a high $\lambda$ (stress test), we can observe system breakdowns and the effectiveness of the Surge Capacity logic.

---

## 6. Performance Analysis and Visualization
The simulation output is rigorously analyzed using key performance indicators (KPIs):
1. **Average Wait Time:** The primary metric. Under heavy loads, FIFO and Priority average wait times grow exponentially.
2. **Critical Wait Time:** Average wait time specifically for High-Severity patients.
3. **Doctor Utilization:** Percentage of time doctors are busy vs. idle.

**Visualization Capabilities:**
- **Live Animation GUI:** Provides real-time visual proof of the queueing theory. Users can visibly observe High-Severity cases (Red dots) bypassing Low-Severity cases (Blue dots) and entering transparent examination rooms.
- **Comparative Bar Charts:** Generated post-simulation via `Matplotlib`. The charts visually demonstrate how the SMART strategy flattens the average wait time to near-zero compared to the massive starvation delays seen in the Priority strategy.

---

## 7. Conclusions
The project successfully demonstrates that traditional static queuing models are inadequate for dynamic healthcare environments. 
- **FIFO** compromises patient safety.
- **Strict Priority** compromises system fairness and causes infinite starvation for minor cases.
- **The SMART Strategy** proves to be highly effective. By combining mathematical Aging to ensure fairness and Dynamic Surge Capacity to handle sudden influxes, it stabilizes the hospital environment, drastically reduces average waiting times, and saves lives.

**Future Work:** 
Future iterations of this system could integrate Machine Learning algorithms to analyze historical arrival data and predict patient surges hours before they occur, allowing hospitals to call in surge doctors proactively rather than reactively.
