# Hospital Triage Scaling Report

### Simulation Summary

| Strategy | Avg Wait | Critical Wait | Max Queue | Utilization | Throughput |
|----------|----------|---------------|-----------|-------------|------------|
| FIFO | 3.01 | 3.05 | 43 | 86.92% | 1.004 |
| Priority | 5.94 | 0.61 | 86 | 86.92% | 1.004 |
| Smart | 0.41 | 0.08 | 42 | 65.19% | 1.004 |


## Analysis
- At 25,000 patients, the Smart System significantly reduces waiting time for critical cases.
- Dynamic prioritization prevents 'starvation' of lower priority patients through the aging mechanism.
