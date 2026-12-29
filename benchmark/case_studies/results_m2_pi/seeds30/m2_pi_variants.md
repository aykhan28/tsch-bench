# M2 predictive intervals: scheduler-level variance (LOSO, rule v2)

6TiSCH seeds 3001-3030, Cooja seeds 3001-3030. Left out of the calibration (no healthy Cooja run): minimal/R3_heavy.

## Table P-1: CSPA (mean 95% coverage over PDR, latency, DC, control) of each held-out scheduler

| Held-out scheduler | v1.6 (within-training residuals) | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|---|
| minimal | 0.88 | 0.88 | 0.88 |
| orchestra | 0.50 | 0.75 | 0.75 |
| orchestra_sender | 1.00 | 1.00 | 1.00 |
| orchestra_link | 1.00 | 1.00 | 1.00 |
| dedicated_static | 0.75 | 1.00 | 1.00 |

## Table P-2: per-metric coverage / mean 95% PI width on the transformed scale (logit or log) / interval score (lower is better)

| Held-out | Metric | v1.6 (within-training residuals) | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|---|---|
| minimal | PDR | 0.92 / 3.95 / 5.01 | 0.92 / 3.94 / 5.04 | 0.91 / 3.95 / 5.02 |
| minimal | Latency [s] | 0.97 / 5.26 / 5.32 | 0.97 / 5.31 / 5.32 | 0.97 / 5.13 / 5.19 |
| minimal | Duty cycle | 0.70 / 3.09 / 6.97 | 0.70 / 3.07 / 6.61 | 0.71 / 3.10 / 5.47 |
| minimal | Control [/node/min] | 0.94 / 0.92 / 1.09 | 0.94 / 1.02 / 1.06 | 0.94 / 0.99 / 1.06 |
| orchestra | PDR | 1.00 / 0.39 / 0.39 | 1.00 / 0.79 / 0.79 | 1.00 / 0.85 / 0.85 |
| orchestra | Latency [s] | 0.00 / 0.16 / 16.49 | 0.00 / 0.52 / 11.95 | 0.00 / 0.15 / 16.00 |
| orchestra | Duty cycle | 0.00 / 0.47 / 4.76 | 1.00 / 1.18 / 1.18 | 1.00 / 0.99 / 0.99 |
| orchestra | Control [/node/min] | 1.00 / 0.33 / 0.33 | 1.00 / 0.59 / 0.59 | 1.00 / 0.80 / 0.80 |
| orchestra_sender | PDR | 1.00 / 0.39 / 0.39 | 1.00 / 0.71 / 0.71 | 1.00 / 0.83 / 0.83 |
| orchestra_sender | Latency [s] | 1.00 / 0.81 / 0.81 | 1.00 / 2.27 / 2.27 | 1.00 / 1.55 / 1.55 |
| orchestra_sender | Duty cycle | 1.00 / 0.78 / 0.78 | 1.00 / 1.64 / 1.64 | 1.00 / 1.63 / 1.63 |
| orchestra_sender | Control [/node/min] | 1.00 / 0.30 / 0.30 | 1.00 / 0.49 / 0.49 | 1.00 / 0.61 / 0.61 |
| orchestra_link | PDR | 1.00 / 0.39 / 0.39 | 1.00 / 0.71 / 0.71 | 1.00 / 0.88 / 0.88 |
| orchestra_link | Latency [s] | 1.00 / 0.74 / 0.74 | 1.00 / 1.37 / 1.37 | 1.00 / 1.47 / 1.47 |
| orchestra_link | Duty cycle | 1.00 / 0.77 / 0.77 | 1.00 / 1.65 / 1.65 | 1.00 / 1.58 / 1.58 |
| orchestra_link | Control [/node/min] | 1.00 / 0.31 / 0.31 | 1.00 / 0.48 / 0.48 | 1.00 / 0.62 / 0.62 |
| dedicated_static | PDR | 1.00 / 0.40 / 0.40 | 1.00 / 0.71 / 0.71 | 1.00 / 0.83 / 0.83 |
| dedicated_static | Latency [s] | 1.00 / 0.98 / 0.98 | 1.00 / 2.92 / 2.92 | 1.00 / 1.53 / 1.53 |
| dedicated_static | Duty cycle | 0.00 / 1.48 / 7.73 | 1.00 / 5.47 / 5.47 | 1.00 / 1.84 / 1.84 |
| dedicated_static | Control [/node/min] | 1.00 / 1.19 / 1.19 | 1.00 / 1.65 / 1.65 | 1.00 / 1.49 / 1.49 |

## Table P-3: width relative to v1.6 (mean over metrics and profiles of width_T / width_T(v1.6))

| Held-out | scheduler-LOO residual pool | random scheduler intercept |
|---|---|---|
| minimal | 1.0x | 1.0x |
| orchestra | 2.4x | 1.9x |
| orchestra_sender | 2.1x | 2.0x |
| orchestra_link | 1.8x | 2.1x |
| dedicated_static | 2.5x | 1.5x |
