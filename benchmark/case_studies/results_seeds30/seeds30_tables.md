### Table S-1 — Runs not healthy under the v2 rule, 10 vs 30 seeds (Jeffreys 95% interval)

| Simulator | Scheduler | Profile | 10 seeds (3001–3010) | 30 seeds (3001–3030) | 30 seeds: why not healthy |
|---|---|---|---|---|---|
| cooja | minimal | R1_light | 4/10 [0.15, 0.70] | 13/30 [0.27, 0.61] | not_formed 1, pdr 4, pdr+lat 7, pdr+no_delivery 1 |
| cooja | minimal | R2_mod | 9/10 [0.62, 0.99] | 27/30 [0.76, 0.97] | not_formed 1, pdr 10, pdr+lat 15, pdr+no_delivery 1 |
| cooja | minimal | R3_heavy | 10/10 [0.78, 1.00] | 30/30 [0.92, 1.00] | not_formed 1, pdr 4, pdr+lat 25 |
| cooja | orchestra | R1_light | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | orchestra | R2_mod | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | orchestra | R3_heavy | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | orchestra_sender | R1_light | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | orchestra_sender | R2_mod | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | orchestra_sender | R3_heavy | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | orchestra_link | R1_light | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | orchestra_link | R2_mod | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | orchestra_link | R3_heavy | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | dedicated_static | R1_light | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | dedicated_static | R2_mod | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| cooja | dedicated_static | R3_heavy | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | minimal | R1_light | 5/10 [0.22, 0.78] | 14/30 [0.30, 0.64] | pdr 14 |
| 6tisch | minimal | R2_mod | 9/10 [0.62, 0.99] | 25/30 [0.67, 0.93] | not_formed 1, pdr 24 |
| 6tisch | minimal | R3_heavy | 8/10 [0.50, 0.96] | 24/30 [0.63, 0.91] | pdr 24 |
| 6tisch | orchestra | R1_light | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | orchestra | R2_mod | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | orchestra | R3_heavy | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | orchestra_sender | R1_light | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | orchestra_sender | R2_mod | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | orchestra_sender | R3_heavy | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | orchestra_link | R1_light | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | orchestra_link | R2_mod | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | orchestra_link | R3_heavy | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | dedicated_static | R1_light | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | dedicated_static | R2_mod | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |
| 6tisch | dedicated_static | R3_heavy | 0/10 [0.00, 0.22] | 0/30 [0.00, 0.08] | — |

### Table S-2 — M2 (leave-one-scheduler-out) CSPA per held-out scheduler, by seed set

6TiSCH seeds / Cooja seeds. Cells with no healthy Cooja run are left out of the calibration (v1.6 rule).

| Seed set | minimal | orchestra | orchestra_sender | orchestra_link | dedicated_static | cells left out |
|---|---|---|---|---|---|---|
| published 10 / 10 (3001-3010) | 0.97 | 0.50 | 1.00 | 0.99 | 0.75 | minimal/R3_heavy |
| 30 / 30 (3001-3030) | 0.89 | 0.50 | 1.00 | 1.00 | 0.75 | minimal/R3_heavy |
| block 2: 10 / 10 (3011-3020) | 0.87 | 0.50 | 1.00 | 1.00 | 0.75 | minimal/R3_heavy |
| block 3: 10 / 10 (3021-3030) | 0.87 | 0.50 | 1.00 | 1.00 | 0.75 | minimal/R3_heavy |
| 6TiSCH 10 / Cooja 30 | 0.93 | 0.50 | 1.00 | 1.00 | 0.75 | minimal/R3_heavy |
| 6TiSCH 30 / Cooja 10 | 0.92 | 0.50 | 1.00 | 1.00 | 0.75 | minimal/R3_heavy |

### Table S-3 — 30 seeds: M2 coverage per metric of each held-out scheduler (Jeffreys 95%, 90 Cooja runs)

| Scheduler | PDR | Latency | DC | Control |
|---|---|---|---|---|
| minimal | 0.93 [0.87, 0.97] | 0.98 [0.93, 1.00] | 0.70 [0.60, 0.79] | 0.94 [0.88, 0.98] |
| orchestra | 1.00 [0.97, 1.00] | 0.00 [0.00, 0.03] | 0.00 [0.00, 0.03] | 1.00 [0.97, 1.00] |
| orchestra_sender | 1.00 [0.97, 1.00] | 1.00 [0.97, 1.00] | 1.00 [0.97, 1.00] | 1.00 [0.97, 1.00] |
| orchestra_link | 1.00 [0.97, 1.00] | 1.00 [0.97, 1.00] | 1.00 [0.97, 1.00] | 1.00 [0.97, 1.00] |
| dedicated_static | 1.00 [0.97, 1.00] | 1.00 [0.97, 1.00] | 0.00 [0.00, 0.03] | 1.00 [0.97, 1.00] |

### Table S-4 — M2 calibration slope b on all five schedulers [95% cluster-bootstrap CI]

| Seed set | PDR | Latency | DC | Control |
|---|---|---|---|---|
| published 10 / 10 (3001-3010) | 0.89 [0.74, 1.00] | 0.86 [0.76, 1.07] | -0.91 [-1.13, -0.28] | -0.73 [-2.74, 0.84] |
| 30 / 30 (3001-3030) | 0.86 [0.70, 1.00] | 0.86 [0.78, 1.09] | -1.04 [-1.24, -0.28] | -1.08 [-2.87, 0.49] |
| block 2: 10 / 10 (3011-3020) | 0.86 [0.72, 1.00] | 0.89 [0.82, 1.13] | -1.05 [-1.25, -0.19] | -1.13 [-2.85, 0.47] |
| block 3: 10 / 10 (3021-3030) | 0.88 [0.72, 1.00] | 0.84 [0.74, 1.08] | -0.99 [-1.22, -0.28] | -1.39 [-3.07, -0.01] |
| 6TiSCH 10 / Cooja 30 | 0.90 [0.76, 1.00] | 0.87 [0.77, 1.06] | -0.87 [-1.01, -0.28] | -0.89 [-2.77, 0.58] |
| 6TiSCH 30 / Cooja 10 | 0.84 [0.67, 1.00] | 0.85 [0.77, 1.10] | -1.10 [-1.29, -0.28] | -0.91 [-2.83, 0.75] |

Reproduction: 300 published runs compared with the same seeds rerun here, 0 differ.
