### Table CS-1 — 6TiSCH source features, congestion index c, predicted P_collapse (M1) and Cooja outcome

Training range of c (Minimal, R1–R4): [-1.52, 1.03].

| Scheduler | Profile | retx | ctrl [/node/min] | ρ_eff | drop rate | 6TiSCH collapse | c | outside training range | P̂_collapse [95% CI] | Cooja collapse |
|---|---|---|---|---|---|---|---|---|---|---|
| minimal | R1_light | 0.400 | 23.83 | 2.368 | 0.0045 | 5/10 | -1.52 | no | 0.49 [0.26, 0.74] | 4/10 |
| minimal | R2_mod | 0.420 | 23.02 | 2.423 | 0.0052 | 9/10 | -0.27 | no | 0.87 [0.76, 0.94] | 9/10 |
| minimal | R3_heavy | 0.443 | 22.47 | 2.536 | 0.0076 | 8/10 | +0.75 | no | 0.97 [0.94, 0.98] | 10/10 |
| orchestra | R1_light | 0.061 | 26.83 | 2.417 | 0.0000 | 0/10 | -7.38 | yes | 0.00 [0.00, 0.01] | 0/10 |
| orchestra | R2_mod | 0.054 | 26.93 | 2.510 | 0.0000 | 0/10 | -7.15 | yes | 0.00 [0.00, 0.01] | 0/10 |
| orchestra | R3_heavy | 0.049 | 26.78 | 2.578 | 0.0000 | 0/10 | -6.94 | yes | 0.00 [0.00, 0.00] | 0/10 |
| orchestra_sender | R1_light | 0.001 | 26.73 | 2.375 | 0.0000 | 0/10 | -8.21 | yes | 0.00 [0.00, 0.00] | 0/10 |
| orchestra_sender | R2_mod | 0.000 | 26.92 | 2.466 | 0.0000 | 0/10 | -7.94 | yes | 0.00 [0.00, 0.00] | 0/10 |
| orchestra_sender | R3_heavy | 0.002 | 26.93 | 2.544 | 0.0000 | 0/10 | -7.65 | yes | 0.00 [0.00, 0.00] | 0/10 |
| orchestra_link | R1_light | 0.003 | 26.97 | 2.390 | 0.0000 | 0/10 | -8.18 | yes | 0.00 [0.00, 0.00] | 0/10 |
| orchestra_link | R2_mod | 0.002 | 26.84 | 2.459 | 0.0000 | 0/10 | -7.93 | yes | 0.00 [0.00, 0.00] | 0/10 |
| orchestra_link | R3_heavy | 0.003 | 26.89 | 2.540 | 0.0000 | 0/10 | -7.64 | yes | 0.00 [0.00, 0.00] | 0/10 |
| dedicated_static | R1_light | 0.001 | 28.44 | 2.502 | 0.0000 | 0/10 | -8.12 | yes | 0.00 [0.00, 0.00] | 0/10 |
| dedicated_static | R2_mod | 0.000 | 28.35 | 2.571 | 0.0000 | 0/10 | -7.86 | yes | 0.00 [0.00, 0.01] | 0/10 |
| dedicated_static | R3_heavy | 0.001 | 28.37 | 2.650 | 0.0000 | 0/10 | -7.58 | yes | 0.00 [0.00, 0.01] | 0/10 |
| msf | R1_light | 0.069 | 26.70 | 2.392 | 0.1010 | 8/10 | +9.75 | yes | 1.00 [1.00, 1.00] | — (no Cooja MSF) |
| msf | R2_mod | 0.071 | 26.54 | 2.468 | 0.0938 | 9/10 | +9.07 | yes | 1.00 [1.00, 1.00] | — (no Cooja MSF) |
| msf | R3_heavy | 0.080 | 26.18 | 2.518 | 0.0799 | 10/10 | +7.35 | yes | 1.00 [1.00, 1.00] | — (no Cooja MSF) |
| msf_l101 | R1_light | 0.002 | 9.77 | 1.174 | 0.0000 | 5/10 | -8.24 | yes | 0.00 [0.00, 0.00] | — (no Cooja MSF) |
| msf_l101 | R2_mod | 0.003 | 9.74 | 1.241 | 0.0000 | 9/10 | -7.45 | yes | 0.00 [0.00, 0.00] | — (no Cooja MSF) |
| msf_l101 | R3_heavy | 0.003 | 9.63 | 1.305 | 0.0002 | 6/10 | -7.57 | yes | 0.00 [0.00, 0.00] | — (no Cooja MSF) |

### Table CS-1b — Per-feature z (sign·(x−μ)/σ with Minimal training μ, σ); c ∝ mean of z

| Scheduler | Profile | retx | ctrl_rate | rho_eff | drop_rate | src_collapse |
|---|---|---|---|---|---|---|
| minimal | R1_light | -1.5 | -1.2 | -1.3 | -1.2 | -1.7 |
| orchestra | R1_light | -19.8 | -4.0 | -0.6 | -4.5 | -4.7 |
| orchestra_sender | R1_light | -23.1 | -3.9 | -1.2 | -4.5 | -4.7 |
| orchestra_link | R1_light | -22.9 | -4.1 | -1.0 | -4.5 | -4.7 |
| dedicated_static | R1_light | -23.1 | -5.5 | +0.8 | -4.5 | -4.7 |
| msf | R1_light | -19.4 | -3.9 | -1.0 | +68.6 | +0.2 |
| msf | R2_mod | -19.3 | -3.7 | +0.3 | +63.4 | +0.8 |
| msf | R3_heavy | -18.8 | -3.4 | +1.1 | +53.3 | +1.4 |
| msf_l101 | R1_light | -23.0 | +12.0 | -20.4 | -4.5 | -1.7 |
| msf_l101 | R2_mod | -23.0 | +12.1 | -19.3 | -4.5 | +0.8 |
| msf_l101 | R3_heavy | -22.9 | +12.2 | -18.3 | -4.4 | -1.1 |

### Table CS-5 — M2 calibration on all five schedulers: T(Cooja healthy) = a + b·T(6TiSCH healthy median)

| Metric | transform | a | b [95% cluster-bootstrap CI] | 6TiSCH x range (original units) |
|---|---|---|---|---|
| PDR | logit | 0.481 | 0.886 [0.737, 1.000] | 96.5% – 98.7% |
| Latency [s] | log | -0.129 | 0.864 [0.761, 1.070] | 0.14 – 3.22 |
| Duty cycle | logit | -6.760 | -0.913 [-1.132, -0.283] | 1.9% – 7.9% |
| Control [/node/min] | log | 4.000 | -0.727 [-2.744, 0.836] | 24.63 – 28.46 |

### Table CS-2 — Case A: MSF, predicted Cooja distribution (median [95% PI])

| Variant / profile | Metric | 6TiSCH MSF healthy median | M1 healthy mode | M1 mixture | M2 healthy mode | M2 mixture |
|---|---|---|---|---|---|---|
| msf R1_light | PDR | 93.8% | 99.7% [96.9%, 99.9%] | 39.5% [0.8%, 98.4%] | 94.7% [93.6%, 96.1%] ⚠ x outside calibration range | 37.3% [0.7%, 98.3%] |
| msf R1_light | Latency [s] | 0.38 | 4.46 [1.39, 14.05] | 105.95 [0.68, 5713.78] | 0.34 [0.30, 0.61] | 105.05 [0.75, 5865.59] |
| msf R1_light | Duty cycle | 2.3% | 1.0% [1.0%, 1.0%] | 76.8% [33.4%, 96.5%] | 3.7% [2.4%, 4.4%] | 76.8% [32.6%, 96.3%] |
| msf R1_light | Control [/node/min] | 27.65 | 4.55 [4.38, 4.71] | 7.42 [2.97, 18.79] | 4.81 [4.17, 5.65] | 7.46 [2.97, 18.93] |
| msf R2_mod | PDR | 91.6% | 99.7% [96.9%, 99.9%] | 40.7% [1.4%, 98.0%] | 93.0% [91.4%, 95.1%] ⚠ x outside calibration range | 41.0% [1.1%, 98.0%] |
| msf R2_mod | Latency [s] | 0.38 | 4.65 [1.39, 13.29] | 75.26 [0.82, 3530.53] | 0.35 [0.30, 0.62] | 76.08 [0.96, 3532.66] |
| msf R2_mod | Duty cycle | 2.3% | 1.0% [1.0%, 1.0%] | 73.6% [28.2%, 95.6%] | 3.7% [2.4%, 4.4%] | 73.6% [29.9%, 95.9%] |
| msf R2_mod | Control [/node/min] | 27.73 | 4.55 [4.39, 4.71] | 7.36 [3.15, 17.54] | 4.86 [4.16, 5.65] | 7.39 [3.24, 17.32] |
| msf R3_heavy | PDR | 88.9% | 99.5% [96.9%, 99.8%] | 45.5% [1.8%, 98.2%] | 91.0% [88.6%, 94.1%] ⚠ x outside calibration range | 44.7% [1.6%, 98.3%] |
| msf R3_heavy | Latency [s] | 0.37 | 4.02 [1.39, 10.76] | 45.21 [0.61, 1568.50] | 0.34 [0.30, 0.60] | 46.13 [0.60, 1530.28] |
| msf R3_heavy | Duty cycle | 6.6% | 1.0% [1.0%, 1.0%] | 63.2% [27.0%, 90.3%] | 1.4% [0.8%, 2.7%] | 62.8% [27.9%, 90.2%] |
| msf R3_heavy | Control [/node/min] | 26.06 | 4.56 [4.42, 4.68] | 7.18 [3.35, 14.47] | 5.14 [4.34, 6.24] | 7.23 [3.42, 13.79] |
| msf_l101 R1_light | PDR | 97.5% | 91.5% [83.9%, 97.6%] | 91.5% [83.9%, 97.6%] | 97.7% [97.4%, 98.1%] | 97.7% [97.4%, 98.1%] |
| msf_l101 R1_light | Latency [s] | 1.33 | 1.27 [0.44, 2.75] | 1.27 [0.44, 2.75] | 1.03 [0.85, 2.01] | 1.03 [0.85, 2.05] |
| msf_l101 R1_light | Duty cycle | 0.7% | 1.0% [1.0%, 1.0%] | 1.0% [1.0%, 1.0%] | 9.5% [4.3%, 13.1%] ⚠ x outside calibration range | 9.5% [4.3%, 13.1%] |
| msf_l101 R1_light | Control [/node/min] | 9.70 | 4.57 [4.40, 4.72] | 4.57 [4.40, 4.72] | 10.34 [2.39, 87.35] ⚠ x outside calibration range | 10.47 [2.40, 90.63] |
| msf_l101 R2_mod | PDR | 98.3% | 92.6% [87.6%, 97.6%] | 92.6% [87.6%, 97.6%] | 98.3% [98.2%, 98.6%] | 98.3% [98.2%, 98.6%] |
| msf_l101 R2_mod | Latency [s] | 1.40 | 1.31 [0.50, 2.75] | 1.31 [0.50, 2.75] | 1.08 [0.89, 2.11] | 1.08 [0.88, 2.08] |
| msf_l101 R2_mod | Duty cycle | 0.7% | 1.0% [1.0%, 1.0%] | 1.0% [1.0%, 1.0%] | 9.3% [4.3%, 12.8%] ⚠ x outside calibration range | 9.3% [4.2%, 12.9%] |
| msf_l101 R2_mod | Control [/node/min] | 9.90 | 4.57 [4.41, 4.70] | 4.57 [4.41, 4.70] | 10.35 [2.46, 86.46] ⚠ x outside calibration range | 10.21 [2.46, 85.64] |
| msf_l101 R3_heavy | PDR | 98.7% | 92.5% [86.8%, 97.6%] | 92.5% [86.8%, 97.6%] | 98.7% [98.6%, 98.9%] | 98.7% [98.6%, 98.9%] |
| msf_l101 R3_heavy | Latency [s] | 1.53 | 1.30 [0.52, 2.75] | 1.30 [0.52, 2.75] | 1.17 [0.93, 2.35] | 1.17 [0.93, 2.46] |
| msf_l101 R3_heavy | Duty cycle | 0.7% | 1.0% [1.0%, 1.0%] | 1.0% [1.0%, 1.0%] | 9.3% [4.2%, 12.8%] ⚠ x outside calibration range | 9.3% [4.4%, 12.7%] |
| msf_l101 R3_heavy | Control [/node/min] | 9.69 | 4.56 [4.43, 4.69] | 4.56 [4.43, 4.69] | 10.62 [2.41, 90.96] ⚠ x outside calibration range | 10.63 [2.41, 90.96] |

### Table CS-3 — Cross-simulator prediction accuracy (6TiSCH → Cooja), per scheduler

CSPA = share of Cooja runs inside the 95% predictive interval, averaged over PDR, latency, DC, control (nominal 0.95). Rel. err = |predicted median / observed Cooja median − 1|, mean over profiles. Minimal is in-sample for M1 (its training data); M2 is leave-one-scheduler-out for every row.

| Scheduler | Method | CSPA | PDR cov | Lat cov | DC cov | Ctrl cov | Lat rel. err | DC rel. err | Ctrl rel. err | |P̂−p| | Brier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| minimal | M1 V4 transfer | **0.97** | 1.00 | 0.97 | 0.93 | 1.00 | 17% | 15% | 2% | 0.05 | 0.113 |
| minimal | M2 V4-C1 + calibration (LOSO) | **0.97** | 1.00 | 0.97 | 0.93 | 1.00 | 27% | 77% | 16% | 0.05 | 0.113 |
| minimal | Naive (6TiSCH runs as-is) | **0.21** | 0.13 | 0.23 | 0.47 | 0.00 | 52% | 373% | 291% | — | — |
| orchestra | M1 V4 transfer | **0.33** | 0.33 | 0.00 | 0.00 | 1.00 | 288% | 64% | 1% | 0.00 | 0.000 |
| orchestra | M2 V4-C1 + calibration (LOSO) | **0.50** | 1.00 | 0.00 | 0.00 | 1.00 | 38% | 42% | 18% | 0.00 | 0.000 |
| orchestra | Naive (6TiSCH runs as-is) | **0.06** | 0.23 | 0.00 | 0.00 | 0.00 | 36% | 23% | 493% | — | — |
| orchestra_sender | M1 V4 transfer | **0.07** | 0.30 | 0.00 | 0.00 | 0.00 | 369% | 76% | 17% | 0.00 | 0.000 |
| orchestra_sender | M2 V4-C1 + calibration (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 3% | 4% | 15% | 0.00 | 0.000 |
| orchestra_sender | Naive (6TiSCH runs as-is) | **0.04** | 0.13 | 0.03 | 0.00 | 0.00 | 5% | 54% | 389% | — | — |
| orchestra_link | M1 V4 transfer | **0.08** | 0.33 | 0.00 | 0.00 | 0.00 | 473% | 76% | 17% | 0.00 | 0.000 |
| orchestra_link | M2 V4-C1 + calibration (LOSO) | **0.99** | 0.97 | 1.00 | 1.00 | 1.00 | 8% | 4% | 14% | 0.00 | 0.000 |
| orchestra_link | Naive (6TiSCH runs as-is) | **0.03** | 0.13 | 0.00 | 0.00 | 0.00 | 5% | 54% | 391% | — | — |
| dedicated_static | M1 V4 transfer | **0.33** | 0.33 | 0.00 | 0.00 | 1.00 | 746% | 71% | 1% | 0.00 | 0.000 |
| dedicated_static | M2 V4-C1 + calibration (LOSO) | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 20% | 29% | 23% | 0.00 | 0.000 |
| dedicated_static | Naive (6TiSCH runs as-is) | **0.30** | 0.33 | 0.87 | 0.00 | 0.00 | 1% | 21% | 527% | — | — |

### Table CS-4 — Case B: Orchestra link-based (ALICE-inspired), per profile (median [95% PI] vs Cooja median)

| Profile | Metric | 6TiSCH median | M1 prediction | M2 prediction (LOSO) | Cooja observed median | M1 cov | M2 cov |
|---|---|---|---|---|---|---|---|
| R1_light | PDR | 97.5% | 91.7% [84.8%, 97.6%] | 97.7% [97.4%, 98.1%] | 97.6% | 100% | 100% |
| R1_light | Latency [s] | 0.22 | 1.18 [0.43, 2.75] | 0.23 [0.18, 0.40] | 0.21 | 0% | 100% |
| R1_light | Duty cycle | 1.9% | 1.0% [1.0%, 1.0%] | 4.1% [2.6%, 5.2%] | 4.2% | 0% | 100% |
| R1_light | Control [/node/min] | 26.98 | 4.57 [4.40, 4.72] | 4.70 [4.26, 5.76] | 5.48 | 0% | 100% |
| R2_mod | PDR | 98.3% | 92.2% [86.9%, 97.6%] | 98.3% [98.2%, 98.6%] | 98.3% | 0% | 90% |
| R2_mod | Latency [s] | 0.22 | 1.24 [0.47, 2.75] | 0.23 [0.19, 0.40] | 0.21 | 0% | 100% |
| R2_mod | Duty cycle | 2.0% | 1.0% [1.0%, 1.0%] | 4.1% [2.6%, 5.2%] | 4.2% | 0% | 100% |
| R2_mod | Control [/node/min] | 26.91 | 4.57 [4.40, 4.75] | 4.69 [4.25, 5.79] | 5.47 | 0% | 100% |
| R3_heavy | PDR | 98.7% | 92.4% [87.4%, 97.6%] | 98.7% [98.6%, 98.9%] | 98.8% | 0% | 100% |
| R3_heavy | Latency [s] | 0.23 | 1.23 [0.49, 2.75] | 0.23 [0.19, 0.40] | 0.21 | 0% | 100% |
| R3_heavy | Duty cycle | 2.0% | 1.0% [1.0%, 1.0%] | 4.1% [2.6%, 5.2%] | 4.2% | 0% | 100% |
| R3_heavy | Control [/node/min] | 26.86 | 4.57 [4.41, 4.70] | 4.72 [4.30, 5.78] | 5.49 | 0% | 100% |
