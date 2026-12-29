### Table CS-1 — 6TiSCH source features, congestion index c, predicted P_collapse (M1) and Cooja outcome

Training range of c (Minimal, R1–R4): [-1.52, 1.03].

| Scheduler | Profile | retx | ctrl [/node/min] | ρ_eff | drop rate | 6TiSCH collapse | c | outside training range | P̂_collapse [95% CI] | Cooja collapse |
|---|---|---|---|---|---|---|---|---|---|---|
| minimal | R1_light | 0.404 | 24.21 | 2.411 | 0.0068 | 14/30 | -1.08 | no | 0.65 [0.46, 0.82] | 13/30 |
| minimal | R2_mod | 0.419 | 23.10 | 2.436 | 0.0064 | 25/30 | -0.16 | no | 0.89 [0.80, 0.95] | 27/30 |
| minimal | R3_heavy | 0.440 | 22.07 | 2.492 | 0.0078 | 24/30 | +0.69 | no | 0.97 [0.93, 0.98] | 30/30 |
| orchestra | R1_light | 0.062 | 26.88 | 2.421 | 0.0000 | 0/30 | -7.35 | yes | 0.00 [0.00, 0.01] | 0/30 |
| orchestra | R2_mod | 0.053 | 26.99 | 2.510 | 0.0000 | 0/30 | -7.17 | yes | 0.00 [0.00, 0.01] | 0/30 |
| orchestra | R3_heavy | 0.052 | 26.84 | 2.588 | 0.0000 | 0/30 | -6.88 | yes | 0.00 [0.00, 0.00] | 0/30 |
| orchestra_sender | R1_light | 0.001 | 26.90 | 2.387 | 0.0000 | 0/30 | -8.20 | yes | 0.00 [0.00, 0.00] | 0/30 |
| orchestra_sender | R2_mod | 0.001 | 26.87 | 2.462 | 0.0000 | 0/30 | -7.94 | yes | 0.00 [0.00, 0.00] | 0/30 |
| orchestra_sender | R3_heavy | 0.001 | 26.90 | 2.542 | 0.0000 | 0/30 | -7.66 | yes | 0.00 [0.00, 0.00] | 0/30 |
| orchestra_link | R1_light | 0.002 | 26.94 | 2.387 | 0.0000 | 0/30 | -8.19 | yes | 0.00 [0.00, 0.00] | 0/30 |
| orchestra_link | R2_mod | 0.002 | 26.87 | 2.461 | 0.0000 | 0/30 | -7.93 | yes | 0.00 [0.00, 0.00] | 0/30 |
| orchestra_link | R3_heavy | 0.003 | 26.86 | 2.539 | 0.0000 | 0/30 | -7.64 | yes | 0.00 [0.00, 0.00] | 0/30 |
| dedicated_static | R1_light | 0.001 | 28.50 | 2.505 | 0.0000 | 0/30 | -8.12 | yes | 0.00 [0.00, 0.00] | 0/30 |
| dedicated_static | R2_mod | 0.000 | 28.42 | 2.576 | 0.0000 | 0/30 | -7.86 | yes | 0.00 [0.00, 0.01] | 0/30 |
| dedicated_static | R3_heavy | 0.001 | 28.34 | 2.650 | 0.0000 | 0/30 | -7.58 | yes | 0.00 [0.00, 0.01] | 0/30 |

### Table CS-1b — Per-feature z (sign·(x−μ)/σ with Minimal training μ, σ); c ∝ mean of z

| Scheduler | Profile | retx | ctrl_rate | rho_eff | drop_rate | src_collapse |
|---|---|---|---|---|---|---|
| minimal | R1_light | -1.2 | -1.6 | -0.6 | +0.4 | -1.9 |
| orchestra | R1_light | -19.7 | -4.1 | -0.5 | -4.5 | -4.7 |
| orchestra_sender | R1_light | -23.0 | -4.1 | -1.0 | -4.5 | -4.7 |
| orchestra_link | R1_light | -23.0 | -4.1 | -1.0 | -4.5 | -4.7 |
| dedicated_static | R1_light | -23.1 | -5.6 | +0.9 | -4.5 | -4.7 |

### Table CS-5 — M2 calibration on all five schedulers: T(Cooja healthy) = a + b·T(6TiSCH healthy median)

| Metric | transform | a | b [95% cluster-bootstrap CI] | 6TiSCH x range (original units) |
|---|---|---|---|---|
| PDR | logit | 0.592 | 0.860 [0.703, 1.000] | 96.4% – 98.7% |
| Latency [s] | log | -0.141 | 0.860 [0.776, 1.094] | 0.14 – 3.28 |
| Duty cycle | logit | -7.235 | -1.037 [-1.240, -0.280] | 1.9% – 5.7% |
| Control [/node/min] | log | 5.155 | -1.076 [-2.874, 0.494] | 24.84 – 28.50 |

### Table CS-2 — Case A: MSF, predicted Cooja distribution (median [95% PI])

| Variant / profile | Metric | 6TiSCH MSF healthy median | M1 healthy mode | M1 mixture | M2 healthy mode | M2 mixture |
|---|---|---|---|---|---|---|

### Table CS-3 — Cross-simulator prediction accuracy (6TiSCH → Cooja), per scheduler

CSPA = share of Cooja runs inside the 95% predictive interval, averaged over PDR, latency, DC, control (nominal 0.95). Rel. err = |predicted median / observed Cooja median − 1|, mean over profiles. Minimal is in-sample for M1 (its training data); M2 is leave-one-scheduler-out for every row.

| Scheduler | Method | CSPA | PDR cov | Lat cov | DC cov | Ctrl cov | Lat rel. err | DC rel. err | Ctrl rel. err | |P̂−p| | Brier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| minimal | M1 V4 transfer | **0.93** | 0.93 | 0.97 | 0.88 | 0.94 | 26% | 207% | 12% | 0.09 | 0.128 |
| minimal | M2 V4-C1 + calibration (LOSO) | **0.89** | 0.93 | 0.98 | 0.70 | 0.94 | 48% | 197% | 14% | 0.09 | 0.128 |
| minimal | Naive (6TiSCH runs as-is) | **0.20** | 0.10 | 0.21 | 0.49 | 0.00 | 59% | 230% | 277% | — | — |
| orchestra | M1 V4 transfer | **0.33** | 0.33 | 0.00 | 0.00 | 1.00 | 288% | 64% | 1% | 0.00 | 0.000 |
| orchestra | M2 V4-C1 + calibration (LOSO) | **0.50** | 1.00 | 0.00 | 0.00 | 1.00 | 37% | 41% | 18% | 0.00 | 0.000 |
| orchestra | Naive (6TiSCH runs as-is) | **0.07** | 0.28 | 0.00 | 0.00 | 0.00 | 34% | 23% | 495% | — | — |
| orchestra_sender | M1 V4 transfer | **0.08** | 0.32 | 0.00 | 0.00 | 0.00 | 370% | 76% | 17% | 0.00 | 0.000 |
| orchestra_sender | M2 V4-C1 + calibration (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 3% | 4% | 14% | 0.00 | 0.000 |
| orchestra_sender | Naive (6TiSCH runs as-is) | **0.09** | 0.34 | 0.02 | 0.00 | 0.00 | 5% | 54% | 391% | — | — |
| orchestra_link | M1 V4 transfer | **0.08** | 0.33 | 0.00 | 0.00 | 0.00 | 473% | 76% | 17% | 0.00 | 0.000 |
| orchestra_link | M2 V4-C1 + calibration (LOSO) | **1.00** | 1.00 | 1.00 | 1.00 | 1.00 | 8% | 4% | 13% | 0.00 | 0.000 |
| orchestra_link | Naive (6TiSCH runs as-is) | **0.06** | 0.22 | 0.01 | 0.00 | 0.00 | 6% | 54% | 391% | — | — |
| dedicated_static | M1 V4 transfer | **0.33** | 0.33 | 0.00 | 0.00 | 1.00 | 745% | 71% | 1% | 0.00 | 0.000 |
| dedicated_static | M2 V4-C1 + calibration (LOSO) | **0.75** | 1.00 | 1.00 | 0.00 | 1.00 | 18% | 27% | 21% | 0.00 | 0.000 |
| dedicated_static | Naive (6TiSCH runs as-is) | **0.29** | 0.22 | 0.92 | 0.00 | 0.00 | 2% | 21% | 528% | — | — |

### Table CS-4 — Case B: Orchestra link-based (ALICE-inspired), per profile (median [95% PI] vs Cooja median)

| Profile | Metric | 6TiSCH median | M1 prediction | M2 prediction (LOSO) | Cooja observed median | M1 cov | M2 cov |
|---|---|---|---|---|---|---|---|
| R1_light | PDR | 97.5% | 91.7% [84.8%, 97.6%] | 97.7% [97.4%, 98.2%] | 97.6% | 100% | 100% |
| R1_light | Latency [s] | 0.22 | 1.18 [0.42, 2.75] | 0.23 [0.19, 0.39] | 0.21 | 0% | 100% |
| R1_light | Duty cycle | 1.9% | 1.0% [1.0%, 1.0%] | 4.1% [2.6%, 5.4%] | 4.2% | 0% | 100% |
| R1_light | Control [/node/min] | 26.94 | 4.57 [4.40, 4.72] | 4.75 [4.26, 5.74] | 5.47 | 0% | 100% |
| R2_mod | PDR | 98.3% | 92.2% [86.9%, 97.6%] | 98.4% [98.2%, 98.7%] | 98.4% | 0% | 100% |
| R2_mod | Latency [s] | 0.22 | 1.24 [0.47, 2.75] | 0.23 [0.19, 0.40] | 0.21 | 0% | 100% |
| R2_mod | Duty cycle | 2.0% | 1.0% [1.0%, 1.0%] | 4.1% [2.6%, 5.5%] | 4.2% | 0% | 100% |
| R2_mod | Control [/node/min] | 26.92 | 4.57 [4.40, 4.75] | 4.74 [4.25, 5.78] | 5.48 | 0% | 100% |
| R3_heavy | PDR | 98.7% | 92.4% [87.4%, 97.6%] | 98.7% [98.5%, 99.0%] | 98.8% | 0% | 100% |
| R3_heavy | Latency [s] | 0.23 | 1.23 [0.49, 2.75] | 0.23 [0.19, 0.39] | 0.21 | 0% | 100% |
| R3_heavy | Duty cycle | 2.0% | 1.0% [1.0%, 1.0%] | 4.1% [2.6%, 5.4%] | 4.2% | 0% | 100% |
| R3_heavy | Control [/node/min] | 26.78 | 4.57 [4.41, 4.70] | 4.77 [4.29, 5.81] | 5.48 | 0% | 100% |
