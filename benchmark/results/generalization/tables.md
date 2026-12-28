Collapse counts use the v2 rule (v1.5: not formed, or PDR against the offered load < 0.90, or latency > 10 s; nf = not formed). The order includes the static control reference, which the leaderboard does not rank. Tables G-5 to G-7 (zero-shot M2) keep the v1 rule (PDR_net < 0.95 or latency > 10 s), because the frozen M2 model was fitted on it; see docs/METRIC_REVISION_V1_5.md.

### Table G-1 — Order on the official key (Cooja, incl. control) and Cooja collapse k/n [Jeffreys 95% CI] per topology

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Static control (ref.) | #1 · 0/10 [0.00, 0.22] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] |
| R1_light | Orchestra RB (rpl_ns) | #2 · 0/10 [0.00, 0.22] | #2 · 0/5 [0.00, 0.38] | #2 · 4/5 [0.37, 0.98] | #2 · 0/5 [0.00, 0.38] |
| R1_light | 6TiSCH Minimal | #3 · 4/10 (1 nf) [0.15, 0.70] | #3 · 0/5 [0.00, 0.38] | #3 · 5/5 (5 nf) [0.62, 1.00] | #3 · 5/5 (2 nf) [0.62, 1.00] |
| R3_heavy | Static control (ref.) | #1 · 0/10 [0.00, 0.22] | #1 · 0/5 [0.00, 0.38] | #1 · 0/5 [0.00, 0.38] | #2 · 1/5 (1 nf) [0.02, 0.63] |
| R3_heavy | Orchestra RB (rpl_ns) | #2 · 0/10 [0.00, 0.22] | #2 · 0/5 [0.00, 0.38] | #2 · 5/5 [0.62, 1.00] | #1 · 0/5 [0.00, 0.38] |
| R3_heavy | 6TiSCH Minimal | #3 · 10/10 [0.78, 1.00] | #3 · 0/5 [0.00, 0.38] | #2 · 5/5 (5 nf) [0.62, 1.00] | #3 · 5/5 (3 nf) [0.62, 1.00] |

### Table G-2 — Cooja healthy-mode medians (PDR against offered load · latency [s] · DC [%])

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Static control (ref.) | 1.003 · 0.15 · 3.49 | 1.003 · 0.15 · 2.96 | 1.003 · 0.15 · 2.87 | 1.004 · 0.14 · 4.72 |
| R1_light | Orchestra RB (rpl_ns) | 1.002 · 0.32 · 2.76 | 1.003 · 0.23 · 2.75 | 0.928 · 0.24 · 2.76 | 1.004 · 0.50 · 2.76 |
| R1_light | 6TiSCH Minimal | 1.000 · 1.79 · 0.99 | 1.003 · 0.88 · 1.00 | — | — |
| R3_heavy | Static control (ref.) | 1.000 · 0.14 · 3.50 | 1.000 · 0.15 · 2.97 | 1.001 · 0.16 · 2.88 | 1.001 · 0.14 · 4.73 |
| R3_heavy | Orchestra RB (rpl_ns) | 1.000 · 0.35 · 2.77 | 1.000 · 0.24 · 2.76 | — | 1.001 · 0.53 · 2.78 |
| R3_heavy | 6TiSCH Minimal | — | 0.997 · 1.54 · 0.99 | — | — |

### Table G-2b — Cooja medians of the runs that were not healthy (PDR against offered load · latency [s]); shown only where such runs exist

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Static control (ref.) | — | — | — | — |
| R1_light | Orchestra RB (rpl_ns) | — | — | 0.784 · 0.23 | — |
| R1_light | 6TiSCH Minimal | 0.135 · 13.23 | — | 0.127 · 16.73 | 0.181 · 17.49 |
| R3_heavy | Static control (ref.) | — | — | — | 0.960 · 0.14 |
| R3_heavy | Orchestra RB (rpl_ns) | — | — | 0.852 · 0.29 | — |
| R3_heavy | 6TiSCH Minimal | 0.149 · 18.35 | — | 0.109 · 22.28 | 0.179 · 25.57 |

### Table G-3 — Order consistency vs tree16_v3 (two schedulers + static control)

| Topology | Profile | Order (1 → 3) | Same order as tree16 | Kendall τ-b |
|---|---|---|---|---|
| tree16_v3 | R1_light | Static control (ref.) > Orchestra RB (rpl_ns) > 6TiSCH Minimal | — | — |
| tree16_v3 | R3_heavy | Static control (ref.) > Orchestra RB (rpl_ns) > 6TiSCH Minimal | — | — |
| T_small_10n | R1_light | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_small_10n | R3_heavy | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_dense_24n | R1_light | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_dense_24n | R3_heavy | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#2) | **tie** (official key equal) | 0.82 |
| T_deep_20n | R1_light | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_deep_20n | R3_heavy | Orchestra RB (rpl_ns) (#1) > Static control (ref.) (#2) > 6TiSCH Minimal (#3) | **no** | 0.33 |

### Table G-4 — CSCS vs Cooja: tree16_v3 → new topology

| Topology | Profile | Scheduler | 6TiSCH CSCS (tree16 → new [90% CI]) | TSCH-Sim CSCS (tree16 → new [90% CI]) |
|---|---|---|---|---|
| T_small_10n | R1_light | Static control (ref.) | 0.73 → **0.73** [0.72, 0.73] | 0.92 → **0.91** [0.90, 0.92] |
| T_small_10n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.64** [0.62, 0.65] | 0.91 → **0.89** [0.86, 0.92] |
| T_small_10n | R1_light | 6TiSCH Minimal | 0.39 → **0.65** [0.61, 0.70] | 0.32 → **0.90** [0.86, 0.92] |
| T_small_10n | R3_heavy | Static control (ref.) | 0.73 → **0.73** [0.73, 0.73] | 0.92 → **0.91** [0.91, 0.92] |
| T_small_10n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.66** [0.64, 0.67] | 0.81 → **0.87** [0.84, 0.90] |
| T_small_10n | R3_heavy | 6TiSCH Minimal | 0.26 → **0.41** [0.13, 0.64] | 0.42 → **0.91** [0.86, 0.92] |
| T_dense_24n | R1_light | Static control (ref.) | 0.73 → **0.73** [0.72, 0.74] | 0.92 → **0.92** [0.91, 0.93] |
| T_dense_24n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.02** [0.00, 0.16] | 0.91 → **0.03** [0.00, 0.25] |
| T_dense_24n | R1_light | 6TiSCH Minimal | 0.39 → **0.47** [0.41, 0.49] | 0.32 → **0.48** [0.45, 0.53] |
| T_dense_24n | R3_heavy | Static control (ref.) | 0.73 → **0.74** [0.74, 0.74] | 0.92 → **0.92** [0.92, 0.93] |
| T_dense_24n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.00** [0.00, 0.00] | 0.81 → **0.00** [0.00, 0.00] |
| T_dense_24n | R3_heavy | 6TiSCH Minimal | 0.26 → **0.46** [0.42, 0.48] | 0.42 → **0.46** [0.43, 0.51] |
| T_deep_20n | R1_light | Static control (ref.) | 0.73 → **0.00** [0.00, 0.00] | 0.92 → **0.91** [0.91, 0.92] |
| T_deep_20n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.00** [0.00, 0.00] | 0.91 → **0.91** [0.89, 0.93] |
| T_deep_20n | R1_light | 6TiSCH Minimal | 0.39 → **0.34** [0.29, 0.40] | 0.32 → **0.08** [0.00, 0.23] |
| T_deep_20n | R3_heavy | Static control (ref.) | 0.73 → **0.03** [0.00, 0.25] | 0.92 → **0.58** [0.15, 0.92] |
| T_deep_20n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.00** [0.00, 0.00] | 0.81 → **0.81** [0.77, 0.86] |
| T_deep_20n | R3_heavy | 6TiSCH Minimal | 0.26 → **0.44** [0.36, 0.46] | 0.42 → **0.70** [0.59, 0.78] |

CSCS pairs: n = 36; Spearman(tree16, new) = 0.47; mean |Δ| = 0.245; mean Δ (new − tree16) = -0.105.
Scheduler order by CSCS within (topology, profile, simulator): argmax same in 9/12, argmin same in 2/12; mean Kendall τ = 0.24.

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
| T_small_10n | Static control (ref.) | R1_light | -11.1 ⚠ | 0.02 / 0/5 | 97.7% [97.1%, 98.5%] / **97.6%** | 0.16 [0.12, 0.29] / **0.15** ⚠ | 3.8% [1.1%, 13.4%] / **3.0%** | 4.66 [3.83, 5.75] / **4.52** ⚠ |
| T_small_10n | Static control (ref.) | R3_heavy | -10.8 ⚠ | 0.02 / 0/5 | 98.7% [98.6%, 99.2%] / **98.8%** ⚠ | 0.16 [0.12, 0.30] / **0.15** ⚠ | 3.8% [1.2%, 12.9%] / **3.0%** | 4.68 [3.89, 5.75] / **4.52** ⚠ |
| T_small_10n | Orchestra RB (rpl_ns) | R1_light | -10.5 ⚠ | 0.02 / 0/5 | 97.7% [97.1%, 98.5%] / **97.6%** | 0.15 [0.12, 0.30] / **0.23** ⚠ | 3.8% [1.2%, 13.5%] / **2.8%** | 4.74 [4.09, 5.73] / **4.49** |
| T_small_10n | Orchestra RB (rpl_ns) | R3_heavy | -10.2 ⚠ | 0.02 / 0/5 | 98.7% [98.6%, 99.2%] / **98.7%** ⚠ | 0.18 [0.15, 0.33] / **0.24** | 3.8% [1.2%, 13.6%] / **2.8%** | 4.73 [4.10, 5.72] / **4.51** |
| T_small_10n | 6TiSCH Minimal | R1_light | -6.4 ⚠ | 0.02 / 0/5 | 97.7% [97.1%, 98.6%] / **97.6%** | 1.10 [0.50, 2.01] / **0.88** | 3.8% [1.2%, 13.6%] / **1.0%** ⚠ | 4.77 [4.07, 5.74] / **4.49** ⚠ |
| T_small_10n | 6TiSCH Minimal | R3_heavy | -5.3 ⚠ | 0.03 / 0/5 | 97.3% [96.4%, 98.4%] / **98.7%** | 1.20 [0.53, 2.27] / **1.54** | 3.7% [1.1%, 11.2%] / **1.0%** ⚠ | 4.76 [4.18, 5.74] / **4.50** |
| T_dense_24n | Static control (ref.) | R1_light | -3.6 ⚠ | 0.07 / 0/5 | 97.7% [97.1%, 98.6%] / **97.6%** | 0.16 [0.13, 0.31] / **0.15** | 3.8% [1.2%, 13.1%] / **2.9%** | 4.98 [4.32, 6.10] / **4.60** |
| T_dense_24n | Static control (ref.) | R3_heavy | -3.0 ⚠ | 0.11 / 0/5 | 98.7% [98.6%, 99.2%] / **98.8%** | 0.16 [0.13, 0.31] / **0.16** | 3.8% [1.1%, 13.4%] / **2.9%** | 5.09 [4.35, 6.16] / **4.58** |
| T_dense_24n | Orchestra RB (rpl_ns) | R1_light | -1.4 ⚠ | 0.29 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_dense_24n | Orchestra RB (rpl_ns) | R3_heavy | -1.1 | 0.34 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_dense_24n | 6TiSCH Minimal | R1_light | +23.6 ⚠ | 0.97 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_dense_24n | 6TiSCH Minimal | R3_heavy | +16.7 ⚠ | 0.97 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_deep_20n | Static control (ref.) | R1_light | -5.1 ⚠ | 0.03 / 0/5 | 97.3% [96.5%, 98.3%] / **97.6%** | 0.15 [0.12, 0.29] / **0.14** ⚠ | 3.7% [1.1%, 13.0%] / **4.7%** | 5.13 [4.37, 6.33] / **4.53** |
| T_deep_20n | Static control (ref.) | R3_heavy | -4.2 ⚠ | 0.05 / 0/5 | 98.5% [98.4%, 99.0%] / **98.8%** | 0.16 [0.12, 0.29] / **0.14** ⚠ | 3.7% [1.1%, 12.6%] / **4.7%** | 5.31 [4.40, 6.35] / **4.53** |
| T_deep_20n | Orchestra RB (rpl_ns) | R1_light | -4.1 ⚠ | 0.06 / 0/5 | 97.3% [96.4%, 98.3%] / **97.6%** | 0.37 [0.27, 0.67] / **0.50** | 3.8% [1.1%, 13.7%] / **2.8%** | 5.40 [4.45, 6.90] / **4.54** |
| T_deep_20n | Orchestra RB (rpl_ns) | R3_heavy | -3.4 ⚠ | 0.08 / 0/5 | 98.5% [98.3%, 99.0%] / **98.8%** | 0.38 [0.27, 0.70] / **0.53** | 3.8% [1.2%, 13.3%] / **2.8%** | 5.49 [4.46, 7.08] / **4.54** |
| T_deep_20n | 6TiSCH Minimal | R1_light | +4.1 ⚠ | 0.97 / 3/5 | 93.5% [87.6%, 96.1%] / **91.4%** ⚠ | 3.29 [0.94, 6.72] / **5.65** ⚠ | 3.3% [1.1%, 14.0%] / **2.1%** | 5.96 [4.46, 9.02] / **5.44** ⚠ |
| T_deep_20n | 6TiSCH Minimal | R3_heavy | +10.0 ⚠ | 0.97 / 5/5 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
