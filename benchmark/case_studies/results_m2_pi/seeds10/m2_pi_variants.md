# M2 predictive intervals: scheduler-level variance (LOSO, rule v2)

6TiSCH seeds 3001-3010, Cooja seeds 3001-3010. Left out of the calibration (no healthy Cooja run): minimal/R3_heavy.

## Table P-1: CSPA (mean 95% coverage over PDR, latency, DC, control) of each held-out scheduler

| Held-out scheduler | v1.6 (within-training residuals) | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|---|
| minimal | 0.95 | 0.97 | 0.97 |
| orchestra | 0.50 | 0.75 | 0.50 |
| orchestra_sender | 1.00 | 1.00 | 1.00 |
| orchestra_link | 0.99 | 1.00 | 1.00 |
| dedicated_static | 0.75 | 1.00 | 1.00 |

## Table P-2: per-metric coverage / mean 95% PI width on the transformed scale (logit or log) / interval score (lower is better)

| Held-out | Metric | v1.6 (within-training residuals) | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|---|---|
| minimal | PDR | 0.97 / 3.92 / 3.97 | 0.97 / 3.90 / 3.94 | 0.97 / 3.92 / 3.96 |
| minimal | Latency [s] | 0.93 / 5.20 / 5.45 | 0.97 / 5.29 / 5.51 | 0.97 / 5.11 / 5.20 |
| minimal | Duty cycle | 0.93 / 3.25 / 4.08 | 0.93 / 3.21 / 4.01 | 0.97 / 3.19 / 3.94 |
| minimal | Control [/node/min] | 0.97 / 0.92 / 1.19 | 1.00 / 0.98 / 0.98 | 1.00 / 0.98 / 0.98 |
| orchestra | PDR | 1.00 / 0.30 / 0.30 | 1.00 / 0.86 / 0.86 | 1.00 / 0.73 / 0.73 |
| orchestra | Latency [s] | 0.00 / 0.12 / 16.93 | 0.00 / 0.67 / 7.22 | 0.00 / 0.15 / 16.42 |
| orchestra | Duty cycle | 0.00 / 0.23 / 12.32 | 1.00 / 1.08 / 1.08 | 0.00 / 0.67 / 2.67 |
| orchestra | Control [/node/min] | 1.00 / 0.33 / 0.33 | 1.00 / 0.66 / 0.66 | 1.00 / 0.82 / 0.82 |
| orchestra_sender | PDR | 1.00 / 0.30 / 0.30 | 1.00 / 0.86 / 0.86 | 1.00 / 0.68 / 0.68 |
| orchestra_sender | Latency [s] | 1.00 / 0.82 / 0.82 | 1.00 / 2.20 / 2.20 | 1.00 / 1.60 / 1.60 |
| orchestra_sender | Duty cycle | 1.00 / 0.72 / 0.72 | 1.00 / 1.51 / 1.51 | 1.00 / 1.44 / 1.44 |
| orchestra_sender | Control [/node/min] | 1.00 / 0.30 / 0.30 | 1.00 / 0.51 / 0.51 | 1.00 / 0.62 / 0.62 |
| orchestra_link | PDR | 0.97 / 0.29 / 0.30 | 1.00 / 0.85 / 0.85 | 1.00 / 0.73 / 0.73 |
| orchestra_link | Latency [s] | 1.00 / 0.77 / 0.77 | 1.00 / 1.28 / 1.28 | 1.00 / 1.50 / 1.50 |
| orchestra_link | Duty cycle | 1.00 / 0.72 / 0.72 | 1.00 / 1.51 / 1.51 | 1.00 / 1.41 / 1.41 |
| orchestra_link | Control [/node/min] | 1.00 / 0.31 / 0.31 | 1.00 / 0.51 / 0.51 | 1.00 / 0.64 / 0.64 |
| dedicated_static | PDR | 1.00 / 0.29 / 0.29 | 1.00 / 0.85 / 0.85 | 1.00 / 0.72 / 0.72 |
| dedicated_static | Latency [s] | 1.00 / 1.00 / 1.00 | 1.00 / 3.06 / 3.06 | 1.00 / 1.60 / 1.60 |
| dedicated_static | Duty cycle | 0.00 / 1.57 / 4.45 | 1.00 / 6.98 / 6.98 | 1.00 / 1.90 / 1.90 |
| dedicated_static | Control [/node/min] | 1.00 / 0.59 / 0.59 | 1.00 / 0.68 / 0.68 | 1.00 / 0.89 / 0.89 |

## Table P-3: width relative to v1.6 (mean over metrics and profiles of width_T / width_T(v1.6))

| Held-out | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|
| minimal | 1.0x | 1.0x |
| orchestra | 3.7x | 2.2x |
| orchestra_sender | 2.3x | 2.1x |
| orchestra_link | 2.1x | 2.1x |
| dedicated_static | 2.9x | 1.7x |
