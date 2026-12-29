# M2 predictive intervals: scheduler-level variance (LOSO, rule v2)

6TiSCH seeds 3001-3010, Cooja seeds 3001-3010. Left out of the calibration (no healthy Cooja run): minimal/R3_heavy.

## Table P-1: CSPA (mean 95% coverage over PDR, latency, DC, control) of each held-out scheduler

| Held-out scheduler | v1.6 (within-training residuals) | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|---|
| minimal | 0.96 | 0.97 | 0.97 |
| orchestra | 0.66 | 1.00 | 0.67 |
| orchestra_sender | 1.00 | 1.00 | 1.00 |
| orchestra_link | 0.99 | 1.00 | 1.00 |
| dedicated_static | 0.50 | 0.95 | 1.00 |

## Table P-2: per-metric coverage / mean 95% PI width on the transformed scale (logit or log) / interval score (lower is better)

| Held-out | Metric | v1.6 (within-training residuals) | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|---|---|
| minimal | PDR | 0.97 / 3.92 / 3.97 | 0.97 / 3.90 / 3.94 | 0.97 / 3.92 / 3.96 |
| minimal | Latency [s] | 0.93 / 4.75 / 5.02 | 0.97 / 4.71 / 4.95 | 0.97 / 4.22 / 4.34 |
| minimal | Duty cycle | 0.93 / 3.25 / 4.08 | 0.93 / 3.21 / 4.01 | 0.97 / 3.19 / 3.94 |
| minimal | Control [/node/min] | 1.00 / 1.06 / 1.06 | 1.00 / 1.23 / 1.23 | 1.00 / 1.05 / 1.05 |
| orchestra | PDR | 1.00 / 0.30 / 0.30 | 1.00 / 0.86 / 0.86 | 1.00 / 0.73 / 0.73 |
| orchestra | Latency [s] | 0.63 / 0.13 / 0.50 | 1.00 / 0.67 / 0.67 | 0.70 / 0.15 / 0.32 |
| orchestra | Duty cycle | 0.00 / 0.23 / 12.32 | 1.00 / 1.08 / 1.08 | 0.00 / 0.67 / 2.67 |
| orchestra | Control [/node/min] | 1.00 / 0.34 / 0.34 | 1.00 / 0.67 / 0.67 | 1.00 / 0.82 / 0.82 |
| orchestra_sender | PDR | 1.00 / 0.30 / 0.30 | 1.00 / 0.86 / 0.86 | 1.00 / 0.69 / 0.69 |
| orchestra_sender | Latency [s] | 1.00 / 0.20 / 0.20 | 1.00 / 0.67 / 0.67 | 1.00 / 0.21 / 0.21 |
| orchestra_sender | Duty cycle | 1.00 / 0.73 / 0.73 | 1.00 / 1.51 / 1.51 | 1.00 / 1.45 / 1.45 |
| orchestra_sender | Control [/node/min] | 1.00 / 0.29 / 0.29 | 1.00 / 0.47 / 0.47 | 1.00 / 0.62 / 0.62 |
| orchestra_link | PDR | 0.97 / 0.29 / 0.30 | 1.00 / 0.85 / 0.85 | 1.00 / 0.73 / 0.73 |
| orchestra_link | Latency [s] | 1.00 / 0.21 / 0.21 | 1.00 / 0.67 / 0.67 | 1.00 / 0.21 / 0.21 |
| orchestra_link | Duty cycle | 1.00 / 0.72 / 0.72 | 1.00 / 1.51 / 1.51 | 1.00 / 1.42 / 1.42 |
| orchestra_link | Control [/node/min] | 1.00 / 0.30 / 0.30 | 1.00 / 0.48 / 0.48 | 1.00 / 0.64 / 0.64 |
| dedicated_static | PDR | 1.00 / 0.29 / 0.29 | 1.00 / 0.85 / 0.85 | 1.00 / 0.72 / 0.72 |
| dedicated_static | Latency [s] | 1.00 / 0.20 / 0.20 | 1.00 / 0.67 / 0.67 | 1.00 / 0.21 / 0.21 |
| dedicated_static | Duty cycle | 0.00 / 1.57 / 4.45 | 1.00 / 6.98 / 6.98 | 1.00 / 1.90 / 1.90 |
| dedicated_static | Control [/node/min] | 0.00 / 0.90 / 2.64 | 0.80 / 1.27 / 1.28 | 1.00 / 1.05 / 1.05 |

## Table P-3: width relative to v1.6 (mean over metrics and profiles of width_T / width_T(v1.6))

| Held-out | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|
| minimal | 1.0x | 1.0x |
| orchestra | 3.7x | 2.2x |
| orchestra_sender | 2.5x | 1.9x |
| orchestra_link | 2.5x | 1.9x |
| dedicated_static | 3.0x | 1.5x |
