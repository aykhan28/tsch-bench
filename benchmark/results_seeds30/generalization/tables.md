Collapse counts use the v2 rule (v1.5: not formed, or PDR against the offered load < 0.90, or latency > 10 s; nf = not formed). The order includes the static control reference, which the leaderboard does not rank. Tables G-5 to G-7 (zero-shot M2) use the v2 rule too: the frozen tree16 M2 model was refitted on it (v1.6, docs/METRIC_REVISION_V1_6.md).

### Table G-1 — Order on the official key (Cooja, incl. control) and Cooja collapse k/n [Jeffreys 95% CI] per topology

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Static control (ref.) | #1 · 0/10 [0.00, 0.22] | #1 · 0/30 [0.00, 0.08] | #1 · 0/30 [0.00, 0.08] | #1 · 0/30 [0.00, 0.08] |
| R1_light | Orchestra RB (rpl_ns) | #2 · 0/10 [0.00, 0.22] | #2 · 0/30 [0.00, 0.08] | #2 · 19/30 [0.46, 0.79] | #2 · 0/30 [0.00, 0.08] |
| R1_light | 6TiSCH Minimal | #3 · 4/10 (1 nf) [0.15, 0.70] | #3 · 0/30 [0.00, 0.08] | #3 · 30/30 (29 nf) [0.92, 1.00] | #3 · 30/30 (17 nf) [0.92, 1.00] |
| R3_heavy | Static control (ref.) | #1 · 0/10 [0.00, 0.22] | #1 · 0/30 [0.00, 0.08] | #1 · 0/30 [0.00, 0.08] | #2 · 1/30 (1 nf) [0.00, 0.15] |
| R3_heavy | Orchestra RB (rpl_ns) | #2 · 0/10 [0.00, 0.22] | #2 · 0/30 [0.00, 0.08] | #2 · 18/30 [0.42, 0.76] | #1 · 1/30 (1 nf) [0.00, 0.15] |
| R3_heavy | 6TiSCH Minimal | #3 · 10/10 [0.78, 1.00] | #3 · 0/30 [0.00, 0.08] | #3 · 30/30 (30 nf) [0.92, 1.00] | #3 · 30/30 (23 nf) [0.92, 1.00] |

### Table G-2 — Cooja healthy-mode medians (PDR against offered load · latency [s] · DC [%])

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Static control (ref.) | 1.003 · 0.15 · 3.49 | 1.003 · 0.14 · 2.96 | 0.999 · 0.15 · 2.87 | 0.999 · 0.14 · 4.72 |
| R1_light | Orchestra RB (rpl_ns) | 1.002 · 0.32 · 2.76 | 1.003 · 0.23 · 2.75 | 0.930 · 0.26 · 2.76 | 0.999 · 0.51 · 2.76 |
| R1_light | 6TiSCH Minimal | 1.000 · 1.79 · 0.99 | 1.003 · 0.82 · 1.00 | — | — |
| R3_heavy | Static control (ref.) | 1.000 · 0.14 · 3.50 | 1.000 · 0.15 · 2.97 | 1.001 · 0.15 · 2.88 | 1.000 · 0.14 · 4.73 |
| R3_heavy | Orchestra RB (rpl_ns) | 1.000 · 0.35 · 2.77 | 1.000 · 0.24 · 2.76 | 0.953 · 0.30 · 2.77 | 1.001 · 0.53 · 2.78 |
| R3_heavy | 6TiSCH Minimal | — | 1.000 · 1.19 · 0.99 | — | — |

### Table G-2b — Cooja medians of the runs that were not healthy (PDR against offered load · latency [s]); shown only where such runs exist

| Profile | Scheduler | tree16 (16n, 4 hop) | T_small_10n | T_dense_24n | T_deep_20n |
|---|---|---|---|---|---|
| R1_light | Static control (ref.) | — | — | — | — |
| R1_light | Orchestra RB (rpl_ns) | — | — | 0.823 · 0.24 | — |
| R1_light | 6TiSCH Minimal | 0.135 · 13.23 | — | 0.125 · 17.84 | 0.289 · 13.87 |
| R3_heavy | Static control (ref.) | — | — | — | 0.960 · 0.14 |
| R3_heavy | Orchestra RB (rpl_ns) | — | — | 0.828 · 0.31 | 0.984 · 0.57 |
| R3_heavy | 6TiSCH Minimal | 0.149 · 18.35 | — | 0.105 · 20.99 | 0.215 · 21.70 |

### Table G-3 — Order consistency vs tree16_v3 (two schedulers + static control)

| Topology | Profile | Order (1 → 3) | Same order as tree16 | Kendall τ-b |
|---|---|---|---|---|
| tree16_v3 | R1_light | Static control (ref.) > Orchestra RB (rpl_ns) > 6TiSCH Minimal | — | — |
| tree16_v3 | R3_heavy | Static control (ref.) > Orchestra RB (rpl_ns) > 6TiSCH Minimal | — | — |
| T_small_10n | R1_light | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_small_10n | R3_heavy | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_dense_24n | R1_light | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_dense_24n | R3_heavy | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_deep_20n | R1_light | Static control (ref.) (#1) > Orchestra RB (rpl_ns) (#2) > 6TiSCH Minimal (#3) | yes | 1.00 |
| T_deep_20n | R3_heavy | Orchestra RB (rpl_ns) (#1) > Static control (ref.) (#2) > 6TiSCH Minimal (#3) | **no** | 0.33 |

### Table G-4 — CSCS vs Cooja: tree16_v3 → new topology

| Topology | Profile | Scheduler | 6TiSCH CSCS (tree16 → new [90% CI]) | TSCH-Sim CSCS (tree16 → new [90% CI]) |
|---|---|---|---|---|
| T_small_10n | R1_light | Static control (ref.) | 0.73 → **0.73** [0.73, 0.73] | 0.92 → **0.91** [0.91, 0.92] |
| T_small_10n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.65** [0.65, 0.66] | 0.91 → **0.92** [0.91, 0.92] |
| T_small_10n | R1_light | 6TiSCH Minimal | 0.39 → **0.52** [0.44, 0.59] | 0.32 → **0.90** [0.88, 0.91] |
| T_small_10n | R3_heavy | Static control (ref.) | 0.73 → **0.73** [0.73, 0.73] | 0.92 → **0.92** [0.91, 0.92] |
| T_small_10n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.65** [0.63, 0.66] | 0.81 → **0.88** [0.86, 0.89] |
| T_small_10n | R3_heavy | 6TiSCH Minimal | 0.26 → **0.37** [0.28, 0.46] | 0.42 → **0.89** [0.87, 0.90] |
| T_dense_24n | R1_light | Static control (ref.) | 0.73 → **0.74** [0.73, 0.74] | 0.92 → **0.92** [0.91, 0.92] |
| T_dense_24n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.07** [0.03, 0.14] | 0.91 → **0.10** [0.03, 0.19] |
| T_dense_24n | R1_light | 6TiSCH Minimal | 0.39 → **0.44** [0.42, 0.47] | 0.32 → **0.54** [0.50, 0.57] |
| T_dense_24n | R3_heavy | Static control (ref.) | 0.73 → **0.74** [0.74, 0.74] | 0.92 → **0.92** [0.92, 0.92] |
| T_dense_24n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.07** [0.03, 0.13] | 0.81 → **0.13** [0.06, 0.26] |
| T_dense_24n | R3_heavy | 6TiSCH Minimal | 0.26 → **0.48** [0.46, 0.50] | 0.42 → **0.50** [0.48, 0.52] |
| T_deep_20n | R1_light | Static control (ref.) | 0.73 → **0.00** [0.00, 0.00] | 0.92 → **0.91** [0.91, 0.91] |
| T_deep_20n | R1_light | Orchestra RB (rpl_ns) | 0.63 → **0.00** [0.00, 0.00] | 0.91 → **0.90** [0.89, 0.91] |
| T_deep_20n | R1_light | 6TiSCH Minimal | 0.39 → **0.46** [0.41, 0.49] | 0.32 → **0.10** [0.03, 0.17] |
| T_deep_20n | R3_heavy | Static control (ref.) | 0.73 → **0.00** [0.00, 0.01] | 0.92 → **0.85** [0.74, 0.92] |
| T_deep_20n | R3_heavy | Orchestra RB (rpl_ns) | 0.64 → **0.00** [0.00, 0.01] | 0.81 → **0.74** [0.64, 0.81] |
| T_deep_20n | R3_heavy | 6TiSCH Minimal | 0.26 → **0.46** [0.42, 0.49] | 0.42 → **0.58** [0.54, 0.62] |

CSCS pairs: n = 36; Spearman(tree16, new) = 0.53; mean |Δ| = 0.226; mean Δ (new − tree16) = -0.092.
Scheduler order by CSCS within (topology, profile, simulator): argmax same in 9/12, argmin same in 5/12; mean Kendall τ = 0.40.

### Table G-5 — Zero-shot out-of-topology M2 (frozen tree16 calibration, no refit)

CSPA_healthy = share of Cooja healthy-mode runs inside the M2 healthy-mode 95% PI (mean over metrics and cells). CSPA_mixture = share of all Cooja runs inside the M2 + V4-C1 mixture 95% PI. Naive = 6TiSCH run values taken as the Cooja predictive distribution.

| Topology | cells (with ≥1 healthy Cooja run) | CSPA healthy (M2) | CSPA mixture (M2 + V4-C1) | CSPA naive | |P̂−p| | Brier | cells with c outside training range |
|---|---|---|---|---|---|---|---|
| T_small_10n | 6 (6) | **0.84** | 0.84 | 0.48 | 0.00 | 0.000 | 6/6 |
| T_dense_24n | 6 (4) | **0.76** | 0.91 | 0.22 | 0.13 | 0.125 | 6/6 |
| T_deep_20n | 6 (4) | **0.88** | 0.93 | 0.23 | 0.03 | 0.012 | 6/6 |
| all three | 18 (14) | **0.83** | 0.89 | 0.31 | 0.05 | 0.046 | 18/18 |

### Table G-6 — Zero-shot M2 per metric (all three topologies): coverage and median relative error (healthy mode)

| Metric | healthy coverage M2 | mixture coverage | naive coverage | median rel. error M2 | median rel. error naive |
|---|---|---|---|---|---|
| PDR | 0.81 | 0.94 | 0.44 | 1% | 1% |
| Latency | 0.80 | 0.85 | 0.43 | 18% | 23% |
| Duty cycle | 0.71 | 0.79 | 0.37 | 117% | 17% |
| Control | 1.00 | 1.00 | 0.00 | 13% | 483% |

### Table G-7 — Zero-shot M2 per cell (healthy mode): predicted median [95% PI] vs Cooja healthy median

| Topology | Scheduler | Profile | c | P̂ / Cooja k/n | PDR | Latency [s] | DC | Control |
|---|---|---|---|---|---|---|---|---|
| T_small_10n | Static control (ref.) | R1_light | -11.8 ⚠ | 0.00 / 0/30 | 97.7% [97.5%, 98.1%] / **97.6%** | 0.15 [0.13, 0.26] / **0.14** ⚠ | 3.6% [2.3%, 4.3%] / **3.0%** | 4.54 [3.66, 5.71] / **4.51** ⚠ |
| T_small_10n | Static control (ref.) | R3_heavy | -11.5 ⚠ | 0.00 / 0/30 | 98.7% [98.6%, 99.0%] / **98.8%** ⚠ | 0.15 [0.13, 0.27] / **0.15** ⚠ | 3.6% [2.3%, 4.3%] / **3.0%** | 4.54 [3.65, 5.71] / **4.51** ⚠ |
| T_small_10n | Orchestra RB (rpl_ns) | R1_light | -11.1 ⚠ | 0.00 / 0/30 | 97.7% [97.5%, 98.1%] / **97.6%** | 0.16 [0.14, 0.30] / **0.23** | 3.9% [2.6%, 4.7%] / **2.8%** | 4.73 [4.06, 5.66] / **4.50** |
| T_small_10n | Orchestra RB (rpl_ns) | R3_heavy | -10.9 ⚠ | 0.00 / 0/30 | 98.7% [98.6%, 99.0%] / **98.8%** ⚠ | 0.17 [0.15, 0.31] / **0.24** | 3.9% [2.6%, 4.7%] / **2.8%** | 4.77 [4.11, 5.64] / **4.51** |
| T_small_10n | 6TiSCH Minimal | R1_light | -7.0 ⚠ | 0.00 / 0/30 | 97.7% [97.5%, 98.1%] / **97.6%** | 1.04 [0.84, 2.04] / **0.82** | 7.7% [4.0%, 10.4%] / **1.0%** ⚠ | 4.80 [3.99, 5.68] / **4.50** ⚠ |
| T_small_10n | 6TiSCH Minimal | R3_heavy | -5.9 ⚠ | 0.00 / 0/30 | 98.4% [98.3%, 98.7%] / **98.8%** | 1.25 [0.98, 2.50] / **1.19** | 7.1% [3.9%, 9.5%] / **1.0%** ⚠ | 4.79 [4.19, 5.63] / **4.51** |
| T_dense_24n | Static control (ref.) | R1_light | -4.5 ⚠ | 0.02 / 0/30 | 97.6% [97.4%, 98.1%] / **97.6%** | 0.16 [0.14, 0.28] / **0.15** | 3.6% [2.4%, 4.4%] / **2.9%** | 5.28 [4.36, 6.38] / **4.59** |
| T_dense_24n | Static control (ref.) | R3_heavy | -3.9 ⚠ | 0.05 / 0/30 | 98.7% [98.6%, 98.9%] / **98.8%** | 0.16 [0.13, 0.28] / **0.15** | 3.6% [2.4%, 4.4%] / **2.9%** | 5.28 [4.34, 6.38] / **4.59** |
| T_dense_24n | Orchestra RB (rpl_ns) | R1_light | -2.7 ⚠ | 0.15 / 19/30 | 97.5% [97.2%, 97.9%] / **91.0%** | 0.36 [0.31, 0.65] / **0.26** | 2.8% [1.8%, 3.7%] / **2.8%** | 5.53 [4.33, 7.52] / **4.56** ⚠ |
| T_dense_24n | Orchestra RB (rpl_ns) | R3_heavy | -1.8 ⚠ | 0.40 / 18/30 | 98.4% [98.3%, 98.7%] / **93.9%** | 0.46 [0.40, 0.83] / **0.30** | 3.1% [2.0%, 3.9%] / **2.8%** | 5.59 [4.31, 7.69] / **4.61** ⚠ |
| T_dense_24n | 6TiSCH Minimal | R1_light | +11.4 ⚠ | 1.00 / 30/30 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_dense_24n | 6TiSCH Minimal | R3_heavy | +12.3 ⚠ | 1.00 / 30/30 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_deep_20n | Static control (ref.) | R1_light | -4.6 ⚠ | 0.02 / 0/30 | 97.3% [97.0%, 97.8%] / **97.6%** | 0.15 [0.12, 0.26] / **0.14** ⚠ | 2.4% [1.6%, 3.4%] / **4.7%** | 5.34 [4.34, 6.77] / **4.53** |
| T_deep_20n | Static control (ref.) | R3_heavy | -3.7 ⚠ | 0.05 / 1/30 | 98.5% [98.4%, 98.8%] / **98.8%** | 0.15 [0.13, 0.26] / **0.14** ⚠ | 2.4% [1.5%, 3.5%] / **4.7%** | 5.36 [4.35, 6.70] / **4.53** |
| T_deep_20n | Orchestra RB (rpl_ns) | R1_light | -3.7 ⚠ | 0.05 / 0/30 | 97.3% [97.0%, 97.8%] / **97.6%** | 0.37 [0.32, 0.67] / **0.51** | 3.9% [2.5%, 4.7%] / **2.8%** | 5.59 [4.31, 7.80] / **4.54** ⚠ |
| T_deep_20n | Orchestra RB (rpl_ns) | R3_heavy | -2.9 ⚠ | 0.11 / 1/30 | 98.5% [98.4%, 98.8%] / **98.8%** | 0.41 [0.35, 0.74] / **0.53** | 3.8% [2.5%, 4.6%] / **2.8%** | 5.64 [4.29, 8.10] / **4.54** ⚠ |
| T_deep_20n | 6TiSCH Minimal | R1_light | +3.7 ⚠ | 1.00 / 30/30 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
| T_deep_20n | 6TiSCH Minimal | R3_heavy | +8.9 ⚠ | 1.00 / 30/30 | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) | — (no healthy Cooja run) |
