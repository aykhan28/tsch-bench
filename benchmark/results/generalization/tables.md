### Table G-1 — Official rank (Cooja) and Cooja collapse k/n [Jeffreys 95% CI] per topology

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Dedicated static | #1 · 0/10 [0.00, 0.22] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] |
| R1_light | Orchestra RB (rpl_ns) | #2 · 0/10 [0.00, 0.22] | #2 · 0/5 [0.00, 0.38] | #2 · 5/5 [0.62, 1.00] | #2 · 0/5 [0.00, 0.38] |
| R1_light | 6TiSCH Minimal | #3 · 2/10 [0.04, 0.50] | #3 · 0/5 [0.00, 0.38] | #2 · 5/5 [0.62, 1.00] | #3 · 3/5 [0.21, 0.91] |
| R3_heavy | Dedicated static | #1 · 0/10 [0.00, 0.22] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] |
| R3_heavy | Orchestra RB (rpl_ns) | #2 · 0/10 [0.00, 0.22] | #2 · 0/5 [0.00, 0.38] | #2 · 5/5 [0.62, 1.00] | #2 · 0/5 [0.00, 0.38] |
| R3_heavy | 6TiSCH Minimal | #3 · 8/10 [0.50, 0.96] | #3 · 0/5 [0.00, 0.38] | #2 · 5/5 [0.62, 1.00] | #3 · 5/5 [0.62, 1.00] |

### Table G-2 — Cooja healthy-mode medians (PDR_net · latency [s] · DC [%])

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Dedicated static | 1.000 · 0.15 · 3.49 | 1.000 · 0.15 · 2.96 | 1.000 · 0.15 · 2.87 | 1.000 · 0.14 · 4.72 |
| R1_light | Orchestra RB (rpl_ns) | 1.000 · 0.32 · 2.76 | 1.000 · 0.23 · 2.75 | — | 1.000 · 0.50 · 2.76 |
| R1_light | 6TiSCH Minimal | 1.000 · 1.93 · 0.99 | 1.000 · 0.88 · 1.00 | — | 0.971 · 5.65 · 2.10 |
| R3_heavy | Dedicated static | 1.000 · 0.14 · 3.50 | 1.000 · 0.15 · 2.97 | 1.000 · 0.16 · 2.88 | 1.000 · 0.14 · 4.73 |
| R3_heavy | Orchestra RB (rpl_ns) | 1.000 · 0.35 · 2.77 | 1.000 · 0.24 · 2.76 | — | 1.000 · 0.53 · 2.78 |
| R3_heavy | 6TiSCH Minimal | 0.993 · 1.36 · 18.95 | 1.000 · 1.54 · 0.99 | — | — |

### Table G-2b — Cooja collapse-mode medians (PDR_net · latency [s]); shown only where runs collapsed

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Dedicated static | — | — | — | — |
| R1_light | Orchestra RB (rpl_ns) | — | — | 0.822 · 0.24 | — |
| R1_light | 6TiSCH Minimal | 0.742 · 32.18 | — | 0.803 · 16.73 | 0.636 · 23.83 |
| R3_heavy | Dedicated static | — | — | — | — |
| R3_heavy | Orchestra RB (rpl_ns) | — | — | 0.852 · 0.29 | — |
| R3_heavy | 6TiSCH Minimal | 0.848 · 21.85 | — | 0.783 · 22.28 | 0.842 · 25.57 |

### Table G-3 — Rank consistency vs tree16_v3 (three schedulers)

| Topology | Profile | Order (1 → 3) | Same order as tree16 | Kendall τ-b |
|---|---|---|---|---|
| tree16_v3 | R1_light | Dedicated static > Orchestra RB (rpl_ns) > 6TiSCH Minimal | — | — |
| tree16_v3 | R3_heavy | Dedicated static > Orchestra RB (rpl_ns) > 6TiSCH Minimal | — | — |
| T_small_10n | R1_light | Dedicated static (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_small_10n | R3_heavy | Dedicated static (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_dense_24n | R1_light | Dedicated static (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#2) | **tie** (official key equal) | 0.82 |
| T_dense_24n | R3_heavy | Dedicated static (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#2) | **tie** (official key equal) | 0.82 |
| T_deep_20n | R1_light | Dedicated static (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_deep_20n | R3_heavy | Dedicated static (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |

### Table G-4 — CSCS vs Cooja: tree16_v3 → new topology

| Topology | Profile | Scheduler | 6TiSCH CSCS (tree16 → new [90% CI]) | TSCH-Sim CSCS (tree16 → new [90% CI]) |
|---|---|---|---|---|
| T_small_10n | R1_light | Dedicated static | 0.73 → **0.73** [0.72, 0.73] | 0.90 → **0.89** [0.87, 0.91] |
| T_small_10n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.64** [0.62, 0.65] | 0.88 → **0.91** [0.90, 0.91] |
| T_small_10n | R1_light | 6TiSCH Minimal | 0.30 → **0.65** [0.61, 0.70] | 0.47 → **0.90** [0.87, 0.91] |
| T_small_10n | R3_heavy | Dedicated static | 0.73 → **0.73** [0.73, 0.73] | 0.87 → **0.87** [0.87, 0.88] |
| T_small_10n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.66** [0.64, 0.67] | 0.83 → **0.85** [0.81, 0.88] |
| T_small_10n | R3_heavy | 6TiSCH Minimal | 0.01 → **0.48** [0.38, 0.64] | 0.01 → **0.86** [0.82, 0.87] |
| T_dense_24n | R1_light | Dedicated static | 0.73 → **0.73** [0.72, 0.74] | 0.90 → **0.89** [0.88, 0.90] |
| T_dense_24n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.00** [0.00, 0.00] | 0.88 → **0.00** [0.00, 0.00] |
| T_dense_24n | R1_light | 6TiSCH Minimal | 0.30 → **0.47** [0.41, 0.49] | 0.47 → **0.62** [0.51, 0.73] |
| T_dense_24n | R3_heavy | Dedicated static | 0.73 → **0.74** [0.74, 0.74] | 0.87 → **0.86** [0.86, 0.87] |
| T_dense_24n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.00** [0.00, 0.00] | 0.83 → **0.00** [0.00, 0.00] |
| T_dense_24n | R3_heavy | 6TiSCH Minimal | 0.01 → **0.46** [0.42, 0.48] | 0.01 → **0.54** [0.48, 0.63] |
| T_deep_20n | R1_light | Dedicated static | 0.73 → **0.69** [0.69, 0.69] | 0.90 → **0.90** [0.89, 0.90] |
| T_deep_20n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.65** [0.65, 0.66] | 0.88 → **0.87** [0.85, 0.89] |
| T_deep_20n | R1_light | 6TiSCH Minimal | 0.30 → **0.07** [0.00, 0.28] | 0.47 → **0.10** [0.00, 0.38] |
| T_deep_20n | R3_heavy | Dedicated static | 0.73 → **0.70** [0.69, 0.70] | 0.87 → **0.86** [0.85, 0.87] |
| T_deep_20n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.66** [0.65, 0.66] | 0.83 → **0.79** [0.77, 0.81] |
| T_deep_20n | R3_heavy | 6TiSCH Minimal | 0.01 → **0.35** [0.18, 0.44] | 0.01 → **0.51** [0.42, 0.62] |

CSCS pairs: n = 36; Spearman(tree16, new) = 0.57; mean |Δ| = 0.224; mean Δ (new − tree16) = +0.017.
Scheduler order by CSCS within (topology, profile, simulator): argmax same in 11/12, argmin same in 5/12; mean Kendall τ = 0.56.

### Table G-5 — Zero-shot out-of-topology M2 (frozen tree16 calibration, no refit)

CSPA_healthy = share of Cooja healthy-mode runs inside the M2 healthy-mode 95% PI (mean over metrics and cells). CSPA_mixture = share of all Cooja runs inside the M2 + V4-C1 mixture 95% PI. Naive = 6TiSCH run values taken as the Cooja predictive distribution.

| Topology | cells (with ≥1 healthy Cooja run) | CSPA healthy (M2) | CSPA mixture (M2 + V4-C1) | CSPA naive | |P̂−p| | Brier | cells with c outside training range |
|---|---|---|---|---|---|---|---|
| T_small_10n | 6 (6) | **0.88** | 0.88 | 0.25 | 0.02 | 0.000 | 6/6 |
| T_dense_24n | 6 (2) | **1.00** | 0.86 | 0.20 | 0.27 | 0.160 | 5/6 |
| T_deep_20n | 6 (5) | **0.90** | 0.94 | 0.09 | 0.10 | 0.065 | 6/6 |
| all three | 18 (13) | **0.90** | 0.89 | 0.18 | 0.13 | 0.075 | 17/18 |

### Table G-6 — Zero-shot M2 per metric (all three topologies): coverage and median relative error (healthy mode)

| Metric | healthy coverage M2 | mixture coverage | naive coverage | median rel. error M2 | median rel. error naive |
|---|---|---|---|---|---|
| PDR | 0.85 | 0.93 | 0.27 | 0% | 0% |
| Latency | 0.96 | 0.92 | 0.28 | 19% | 14% |
| Duty cycle | 0.81 | 0.82 | 0.18 | 71% | 46% |
| Control | 1.00 | 0.89 | 0.00 | 10% | 475% |

### Table G-7 — Zero-shot M2 per cell (healthy mode): predicted median [95% PI] vs Cooja healthy median

| Topology | Scheduler | Profile | c | P̂ / Cooja k/n | PDR | Latency [s] | DC | Control |
|---|---|---|---|---|---|---|---|---|
| T_small_10n | Dedicated static | R1_light | -11.1 ⚠ | 0.02 / 0/5 | 97.7% [97.1%, 98.5%] / **97.6%** | 0.16 [0.12, 0.29] / **0.15** ⚠ | 3.8% [1.1%, 13.4%] / **3.0%** | 4.66 [3.83, 5.75] / **4.52** ⚠ |
| T_small_10n | Dedicated static | R3_heavy | -10.8 ⚠ | 0.02 / 0/5 | 98.7% [98.6%, 99.2%] / **98.8%** ⚠ | 0.16 [0.12, 0.30] / **0.15** ⚠ | 3.8% [1.2%, 12.9%] / **3.0%** | 4.68 [3.89, 5.75] / **4.52** ⚠ |
| T_small_10n | Orchestra RB (rpl_ns) | R1_light | -10.5 ⚠ | 0.02 / 0/5 | 97.7% [97.1%, 98.5%] / **97.6%** | 0.15 [0.12, 0.30] / **0.23** ⚠ | 3.8% [1.2%, 13.5%] / **2.8%** | 4.74 [4.09, 5.73] / **4.49** |
| T_small_10n | Orchestra RB (rpl_ns) | R3_heavy | -10.2 ⚠ | 0.02 / 0/5 | 98.7% [98.6%, 99.2%] / **98.7%** ⚠ | 0.18 [0.15, 0.33] / **0.24** | 3.8% [1.2%, 13.6%] / **2.8%** | 4.73 [4.10, 5.72] / **4.51** |
| T_small_10n | 6TiSCH Minimal | R1_light | -6.4 ⚠ | 0.02 / 0/5 | 97.7% [97.1%, 98.6%] / **97.6%** | 1.10 [0.50, 2.01] / **0.88** | 3.8% [1.2%, 13.6%] / **1.0%** ⚠ | 4.77 [4.07, 5.74] / **4.49** ⚠ |
| T_small_10n | 6TiSCH Minimal | R3_heavy | -5.3 ⚠ | 0.03 / 0/5 | 97.3% [96.4%, 98.4%] / **98.7%** | 1.20 [0.53, 2.27] / **1.54** | 3.7% [1.1%, 11.2%] / **1.0%** ⚠ | 4.76 [4.18, 5.74] / **4.50** |
| T_dense_24n | Dedicated static | R1_light | -3.6 ⚠ | 0.07 / 0/5 | 97.7% [97.1%, 98.6%] / **97.6%** | 0.16 [0.13, 0.31] / **0.15** | 3.8% [1.2%, 13.1%] / **2.9%** | 4.98 [4.32, 6.10] / **4.60** |
| T_dense_24n | Dedicated static | R3_heavy | -3.0 ⚠ | 0.11 / 0/5 | 98.7% [98.6%, 99.2%] / **98.8%** | 0.16 [0.13, 0.31] / **0.16** | 3.8% [1.1%, 13.4%] / **2.9%** | 5.09 [4.35, 6.16] / **4.58** |
| T_dense_24n | Orchestra RB (rpl_ns) | R1_light | -1.4 ⚠ | 0.29 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_dense_24n | Orchestra RB (rpl_ns) | R3_heavy | -1.1 | 0.34 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_dense_24n | 6TiSCH Minimal | R1_light | +23.6 ⚠ | 0.97 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_dense_24n | 6TiSCH Minimal | R3_heavy | +16.7 ⚠ | 0.97 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_deep_20n | Dedicated static | R1_light | -5.1 ⚠ | 0.03 / 0/5 | 97.3% [96.5%, 98.3%] / **97.6%** | 0.15 [0.12, 0.29] / **0.14** ⚠ | 3.7% [1.1%, 13.0%] / **4.7%** | 5.13 [4.37, 6.33] / **4.53** |
| T_deep_20n | Dedicated static | R3_heavy | -4.2 ⚠ | 0.05 / 0/5 | 98.5% [98.4%, 99.0%] / **98.8%** | 0.16 [0.12, 0.29] / **0.14** ⚠ | 3.7% [1.1%, 12.6%] / **4.7%** | 5.31 [4.40, 6.35] / **4.53** |
| T_deep_20n | Orchestra RB (rpl_ns) | R1_light | -4.1 ⚠ | 0.06 / 0/5 | 97.3% [96.4%, 98.3%] / **97.6%** | 0.37 [0.27, 0.67] / **0.50** | 3.8% [1.1%, 13.7%] / **2.8%** | 5.40 [4.45, 6.90] / **4.54** |
| T_deep_20n | Orchestra RB (rpl_ns) | R3_heavy | -3.4 ⚠ | 0.08 / 0/5 | 98.5% [98.3%, 99.0%] / **98.8%** | 0.38 [0.27, 0.70] / **0.53** | 3.8% [1.2%, 13.3%] / **2.8%** | 5.49 [4.46, 7.08] / **4.54** |
| T_deep_20n | 6TiSCH Minimal | R1_light | +4.1 ⚠ | 0.97 / 3/5 | 93.5% [87.6%, 96.1%] / **91.4%** ⚠ | 3.29 [0.94, 6.72] / **5.65** ⚠ | 3.3% [1.1%, 14.0%] / **2.1%** | 5.96 [4.46, 9.02] / **5.44** ⚠ |
| T_deep_20n | 6TiSCH Minimal | R3_heavy | +10.0 ⚠ | 0.97 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
