### Table CS-1 — 6TiSCH source features, congestion index c, predicted P_collapse (M1) and Cooja outcome

Training range of c (Minimal, R1–R4): [-1.30, 1.27].

| Scheduler | Profile | retx | ctrl [/node/min] | ρ_eff | drop rate | 6TiSCH collapse | c | outside training range | P̂_collapse [95% CI] | Cooja collapse |
|---|---|---|---|---|---|---|---|---|---|---|
| minimal | R1_light | 0.400 | 23.83 | 2.368 | 0.0045 | 0/10 | -1.30 | no | 0.34 [0.15, 0.54] | 2/10 |
| minimal | R2_mod | 0.420 | 23.02 | 2.423 | 0.0052 | 0/10 | -0.57 | no | 0.49 [0.33, 0.66] | 6/10 |
| minimal | R3_heavy | 0.443 | 22.47 | 2.536 | 0.0076 | 0/10 | +0.60 | no | 0.74 [0.58, 0.90] | 8/10 |
| orchestra | R1_light | 0.061 | 26.83 | 2.417 | 0.0000 | 0/10 | -6.60 | yes | 0.01 [0.00, 0.11] | 0/10 |
| orchestra | R2_mod | 0.054 | 26.93 | 2.510 | 0.0000 | 0/10 | -6.37 | yes | 0.02 [0.00, 0.12] | 0/10 |
| orchestra | R3_heavy | 0.049 | 26.78 | 2.578 | 0.0000 | 0/10 | -6.15 | yes | 0.02 [0.00, 0.13] | 0/10 |
| orchestra_sender | R1_light | 0.001 | 26.73 | 2.375 | 0.0000 | 0/10 | -7.45 | yes | 0.01 [0.00, 0.16] | 0/10 |
| orchestra_sender | R2_mod | 0.000 | 26.92 | 2.466 | 0.0000 | 0/10 | -7.17 | yes | 0.01 [0.00, 0.07] | 0/10 |
| orchestra_sender | R3_heavy | 0.002 | 26.93 | 2.544 | 0.0000 | 0/10 | -6.88 | yes | 0.02 [0.00, 0.14] | 0/10 |
| orchestra_link | R1_light | 0.003 | 26.97 | 2.390 | 0.0000 | 0/10 | -7.42 | yes | 0.01 [0.00, 0.16] | 0/10 |
| orchestra_link | R2_mod | 0.002 | 26.84 | 2.459 | 0.0000 | 0/10 | -7.16 | yes | 0.02 [0.00, 0.17] | 0/10 |
| orchestra_link | R3_heavy | 0.003 | 26.89 | 2.540 | 0.0000 | 0/10 | -6.87 | yes | 0.01 [0.00, 0.05] | 0/10 |
| dedicated_static | R1_light | 0.001 | 28.44 | 2.502 | 0.0000 | 0/10 | -7.36 | yes | 0.01 [0.00, 0.09] | 0/10 |
| dedicated_static | R2_mod | 0.000 | 28.35 | 2.571 | 0.0000 | 0/10 | -7.10 | yes | 0.01 [0.00, 0.07] | 0/10 |
| dedicated_static | R3_heavy | 0.001 | 28.37 | 2.650 | 0.0000 | 0/10 | -6.81 | yes | 0.02 [0.00, 0.19] | 0/10 |
| msf | R1_light | 0.069 | 26.70 | 2.392 | 0.1010 | 4/10 | +11.86 | yes | 1.00 [0.99, 1.00] | — (no Cooja MSF) |
| msf | R2_mod | 0.071 | 26.54 | 2.468 | 0.0938 | 5/10 | +11.54 | yes | 1.00 [0.98, 1.00] | — (no Cooja MSF) |
| msf | R3_heavy | 0.080 | 26.18 | 2.518 | 0.0799 | 5/10 | +9.65 | yes | 0.99 [0.97, 1.00] | — (no Cooja MSF) |
| msf_l101 | R1_light | 0.002 | 9.77 | 1.174 | 0.0000 | 0/10 | -8.16 | yes | 0.02 [0.00, 0.18] | — (no Cooja MSF) |
| msf_l101 | R2_mod | 0.003 | 9.74 | 1.241 | 0.0000 | 0/10 | -7.91 | yes | 0.01 [0.00, 0.05] | — (no Cooja MSF) |
| msf_l101 | R3_heavy | 0.003 | 9.63 | 1.305 | 0.0002 | 0/10 | -7.62 | yes | 0.01 [0.00, 0.09] | — (no Cooja MSF) |

### Table CS-1b — Per-feature z (sign·(x−μ)/σ with Minimal training μ, σ); c ∝ mean of z

| Scheduler | Profile | retx | ctrl_rate | rho_eff | drop_rate | src_collapse |
|---|---|---|---|---|---|---|
| minimal | R1_light | -1.5 | -1.2 | -1.3 | -1.2 | -0.6 |
| orchestra | R1_light | -19.8 | -4.0 | -0.6 | -4.5 | -0.6 |
| orchestra_sender | R1_light | -23.1 | -3.9 | -1.2 | -4.5 | -0.6 |
| orchestra_link | R1_light | -22.9 | -4.1 | -1.0 | -4.5 | -0.6 |
| dedicated_static | R1_light | -23.1 | -5.5 | +0.8 | -4.5 | -0.6 |
| msf | R1_light | -19.4 | -3.9 | -1.0 | +68.6 | +8.7 |
| msf | R2_mod | -19.3 | -3.7 | +0.3 | +63.4 | +11.0 |
| msf | R3_heavy | -18.8 | -3.4 | +1.1 | +53.3 | +11.0 |
| msf_l101 | R1_light | -23.0 | +12.0 | -20.4 | -4.5 | -0.6 |
| msf_l101 | R2_mod | -23.0 | +12.1 | -19.3 | -4.5 | -0.6 |
| msf_l101 | R3_heavy | -22.9 | +12.2 | -18.3 | -4.4 | -0.6 |

### Table CS-5 — M2 calibration on all five schedulers: T(Cooja healthy) = a + b·T(6TiSCH healthy median)

| Metric | transform | a | b [95% cluster-bootstrap CI] | 6TiSCH x range (original units) |
|---|---|---|---|---|
| PDR | logit | 0.459 | 0.891 [0.691, 1.211] | 95.8% – 98.7% |
| Latency [s] | log | -0.168 | 0.837 [0.489, 0.971] | 0.14 – 3.53 |
| Duty cycle | logit | -3.609 | -0.088 [-0.465, 0.767] | 1.9% – 11.7% |
| Control [/node/min] | log | 3.319 | -0.520 [-1.761, 0.166] | 22.40 – 28.46 |

### Table CS-2 — Case A: MSF, predicted Cooja distribution (median [95% PI])

| Variant / profile | Metric | 6TiSCH MSF healthy median | M1 healthy mode | M1 mixture | M2 healthy mode | M2 mixture |
|---|---|---|---|---|---|---|
| msf R1_light | PDR | 90.2% | 67.4% [0.4%, 99.8%] | 58.9% [4.4%, 94.8%] | 92.1% [84.7%, 95.5%] ⚠ x outside calibration range | 60.5% [4.6%, 94.9%] |
| msf R1_light | Latency [s] | 0.36 | 11.44 [0.00, 1048.75] | 24.74 [1.52, 507.92] | 0.33 [0.25, 0.61] | 25.07 [1.52, 494.09] |
| msf R1_light | Duty cycle | 8.2% | 100.0% [97.7%, 100.0%] | 76.1% [31.1%, 97.5%] | 3.4% [1.0%, 13.1%] | 75.9% [30.8%, 97.5%] |
| msf R1_light | Control [/node/min] | 25.55 | 14.48 [2.51, 57.89] | 4.28 [2.15, 8.62] | 5.16 [4.35, 6.23] | 4.28 [2.15, 8.57] |
| msf R2_mod | PDR | 90.6% | 74.0% [0.5%, 99.9%] | 62.7% [3.6%, 95.3%] | 92.5% [85.5%, 95.5%] ⚠ x outside calibration range | 62.6% [3.5%, 95.4%] |
| msf R2_mod | Latency [s] | 0.37 | 9.15 [0.00, 631.78] | 26.27 [1.60, 654.43] | 0.34 [0.26, 0.62] | 27.63 [1.38, 795.01] |
| msf R2_mod | Duty cycle | 8.8% | 100.0% [97.2%, 100.0%] | 76.5% [28.1%, 97.5%] | 3.4% [0.9%, 13.5%] | 76.1% [27.2%, 97.1%] |
| msf R2_mod | Control [/node/min] | 25.41 | 14.89 [3.10, 61.34] | 4.27 [2.17, 8.61] | 5.21 [4.35, 6.32] | 4.25 [2.15, 8.45] |
| msf R3_heavy | PDR | 90.3% | 76.8% [1.2%, 99.9%] | 63.1% [9.6%, 93.6%] | 92.2% [85.3%, 95.4%] ⚠ x outside calibration range | 62.8% [9.5%, 93.5%] |
| msf R3_heavy | Latency [s] | 0.36 | 9.65 [0.00, 328.14] | 27.35 [2.31, 293.34] | 0.33 [0.25, 0.61] | 27.35 [2.13, 292.41] |
| msf R3_heavy | Duty cycle | 8.5% | 99.8% [90.8%, 100.0%] | 66.6% [26.8%, 94.5%] | 3.4% [0.9%, 13.0%] | 65.9% [26.0%, 94.4%] |
| msf R3_heavy | Control [/node/min] | 25.27 | 13.22 [2.98, 44.57] | 4.67 [2.66, 9.01] | 5.15 [4.37, 6.33] | 4.69 [2.65, 8.79] |
| msf_l101 R1_light | PDR | 97.5% | 99.2% [78.7%, 100.0%] | 99.2% [73.5%, 100.0%] | 97.6% [97.1%, 98.5%] | 97.6% [93.9%, 98.5%] |
| msf_l101 R1_light | Latency [s] | 1.39 | 0.86 [0.06, 732.19] | 0.88 [0.06, 732.19] | 1.09 [0.50, 2.08] | 1.09 [0.50, 2.38] |
| msf_l101 R1_light | Duty cycle | 0.7% | 0.0% [0.0%, 0.2%] | 0.0% [0.0%, 0.3%] | 3.9% [1.2%, 13.0%] ⚠ x outside calibration range | 3.9% [1.1%, 12.7%] |
| msf_l101 R1_light | Control [/node/min] | 9.71 | 2.70 [1.13, 7.23] | 2.70 [1.14, 7.95] | 8.55 [4.35, 38.52] ⚠ x outside calibration range | 8.56 [4.43, 38.34] |
| msf_l101 R2_mod | PDR | 98.3% | 99.1% [74.9%, 100.0%] | 99.0% [73.2%, 100.0%] | 98.3% [98.2%, 99.0%] | 98.3% [98.1%, 99.0%] |
| msf_l101 R2_mod | Latency [s] | 1.44 | 0.91 [0.07, 523.06] | 0.94 [0.07, 523.06] | 1.12 [0.54, 2.14] | 1.12 [0.54, 2.22] |
| msf_l101 R2_mod | Duty cycle | 0.7% | 0.0% [0.0%, 0.2%] | 0.0% [0.0%, 0.2%] | 3.8% [1.2%, 12.9%] ⚠ x outside calibration range | 3.9% [1.2%, 12.0%] |
| msf_l101 R2_mod | Control [/node/min] | 9.76 | 2.88 [1.17, 7.18] | 2.92 [1.17, 8.66] | 8.49 [4.30, 39.02] ⚠ x outside calibration range | 8.42 [4.32, 37.97] |
| msf_l101 R3_heavy | PDR | 98.7% | 99.1% [81.3%, 100.0%] | 99.1% [77.6%, 100.0%] | 98.7% [98.5%, 99.2%] | 98.7% [96.3%, 99.2%] |
| msf_l101 R3_heavy | Latency [s] | 1.44 | 1.03 [0.08, 178.41] | 1.06 [0.08, 178.41] | 1.12 [0.54, 2.11] | 1.13 [0.52, 2.23] |
| msf_l101 R3_heavy | Duty cycle | 0.7% | 0.0% [0.0%, 0.3%] | 0.0% [0.0%, 0.9%] | 3.9% [1.1%, 13.3%] ⚠ x outside calibration range | 3.9% [1.1%, 14.1%] |
| msf_l101 R3_heavy | Control [/node/min] | 9.64 | 2.65 [1.23, 7.29] | 2.67 [1.23, 7.91] | 8.54 [4.33, 40.22] ⚠ x outside calibration range | 8.58 [4.33, 40.26] |

### Table CS-3 — Cross-simulator prediction accuracy (6TiSCH → Cooja), per scheduler

CSPA = share of Cooja runs inside the 95% predictive interval, averaged over PDR, latency, DC, control (nominal 0.95). Rel. err = |predicted median / observed Cooja median − 1|, mean over profiles. Minimal is in-sample for M1 (its training data); M2 is leave-one-scheduler-out for every row.

| Scheduler | Method | CSPA | PDR cov | Lat cov | DC cov | Ctrl cov | Lat rel. err | DC rel. err | Ctrl rel. err | |P̂−p| | Brier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| minimal | M1 V4 transfer | **0.96** | 1.00 | 0.90 | 0.97 | 0.97 | 21% | 137% | 9% | 0.10 | 0.198 |
| minimal | M2 V4-C1 + calibration (LOSO) | **0.80** | 0.63 | 0.90 | 1.00 | 0.67 | 17% | 60% | 23% | 0.10 | 0.198 |
| minimal | Naive (6TiSCH runs as-is) | **0.21** | 0.13 | 0.23 | 0.47 | 0.00 | 52% | 373% | 291% | — | — |
| orchestra | M1 V4 transfer | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 265% | 99% | 29% | 0.02 | 0.000 |
| orchestra | M2 V4-C1 + calibration (LOSO) | **0.99** | 1.00 | 0.97 | 1.00 | 1.00 | 38% | 49% | 19% | 0.02 | 0.000 |
| orchestra | Naive (6TiSCH runs as-is) | **0.06** | 0.23 | 0.00 | 0.00 | 0.00 | 36% | 23% | 493% | — | — |
| orchestra_sender | M1 V4 transfer | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 291% | 100% | 47% | 0.01 | 0.000 |
| orchestra_sender | M2 V4-C1 + calibration (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 2% | 18% | 15% | 0.01 | 0.000 |
| orchestra_sender | Naive (6TiSCH runs as-is) | **0.04** | 0.13 | 0.03 | 0.00 | 0.00 | 5% | 54% | 389% | — | — |
| orchestra_link | M1 V4 transfer | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 452% | 100% | 46% | 0.01 | 0.000 |
| orchestra_link | M2 V4-C1 + calibration (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 10% | 18% | 14% | 0.01 | 0.000 |
| orchestra_link | Naive (6TiSCH runs as-is) | **0.03** | 0.13 | 0.00 | 0.00 | 0.00 | 5% | 54% | 391% | — | — |
| dedicated_static | M1 V4 transfer | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 659% | 100% | 33% | 0.01 | 0.000 |
| dedicated_static | M2 V4-C1 + calibration (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 25% | 11% | 16% | 0.01 | 0.000 |
| dedicated_static | Naive (6TiSCH runs as-is) | **0.30** | 0.33 | 0.87 | 0.00 | 0.00 | 1% | 21% | 527% | — | — |

### Table CS-4 — Case B: Orchestra link-based (ALICE-inspired), per profile (median [95% PI] vs Cooja median)

| Profile | Metric | 6TiSCH median | M1 prediction | M2 prediction (LOSO) | Cooja observed median | M1 cov | M2 cov |
|---|---|---|---|---|---|---|---|
| R1_light | PDR | 97.5% | 99.1% [74.3%, 100.0%] | 97.7% [93.4%, 98.5%] | 97.6% | 100% | 100% |
| R1_light | Latency [s] | 0.22 | 1.38 [0.09, 547.81] | 0.23 [0.17, 0.52] | 0.21 | 100% | 100% |
| R1_light | Duty cycle | 1.9% | 0.0% [0.0%, 0.6%] | 3.5% [1.0%, 13.1%] | 4.2% | 0% | 100% |
| R1_light | Control [/node/min] | 26.98 | 2.85 [1.26, 7.30] | 4.70 [4.17, 6.13] | 5.48 | 100% | 100% |
| R2_mod | PDR | 98.3% | 99.2% [76.9%, 100.0%] | 98.3% [94.4%, 98.9%] | 98.3% | 100% | 100% |
| R2_mod | Latency [s] | 0.22 | 1.10 [0.09, 76.11] | 0.24 [0.18, 0.50] | 0.21 | 100% | 100% |
| R2_mod | Duty cycle | 2.0% | 0.0% [0.0%, 0.6%] | 3.5% [1.0%, 13.2%] | 4.2% | 0% | 100% |
| R2_mod | Control [/node/min] | 26.91 | 3.04 [1.38, 7.71] | 4.70 [4.19, 6.46] | 5.47 | 100% | 100% |
| R3_heavy | PDR | 98.7% | 99.0% [78.3%, 99.9%] | 98.7% [96.3%, 99.2%] | 98.8% | 100% | 100% |
| R3_heavy | Latency [s] | 0.23 | 1.04 [0.11, 215.05] | 0.23 [0.18, 0.47] | 0.21 | 100% | 100% |
| R3_heavy | Duty cycle | 2.0% | 0.0% [0.0%, 0.4%] | 3.5% [1.0%, 13.1%] | 4.2% | 0% | 100% |
| R3_heavy | Control [/node/min] | 26.86 | 3.05 [1.45, 8.14] | 4.70 [4.18, 6.05] | 5.49 | 100% | 100% |
