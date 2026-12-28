# Cooja twin of the Grenoble testbed: night-campaign cells

Not healthy k/n under the v2 rule [Jeffreys 95 %] (nf = not formed); medians of PDR against the offered load · latency [s] · duty cycle, over all runs and over the healthy runs. tree16_v3 = the benchmark's Cooja reference topology (10 seeds), for comparison.

## R1_light

| Scheduler | Scenario | k/n not healthy | all runs: PDR · lat · DC | healthy: PDR · lat · DC |
|---|---|---|---|---|
| minimal | grenoble16_dgrm | 30/30 (28 nf) [0.92, 1.00] | 0.147 · 19.70 · 0.0589 | — · — · — |
| minimal | grenoble16_udgm | 10/10 (10 nf) [0.78, 1.00] | 0.067 · 32.56 · 0.1088 | — · — · — |
| minimal | tree16_v3 | 4/10 (1 nf) [0.15, 0.70] | 0.993 · 2.40 · 0.0099 | 1.000 · 1.79 · 0.0099 |
| orchestra | grenoble16_dgrm | 30/30 [0.92, 1.00] | 0.509 · 0.54 · 0.0412 | — · — · — |
| orchestra | grenoble16_udgm | 10/10 [0.78, 1.00] | 0.562 · 0.44 · 0.0322 | — · — · — |
| orchestra | grenoble16_dgrm_fix3355 | 0/10 [0.00, 0.22] | 1.000 · 0.58 · 0.0280 | 1.000 · 0.58 · 0.0280 |
| orchestra | tree16_v3 | 0/10 [0.00, 0.22] | 1.002 · 0.32 · 0.0276 | 1.002 · 0.32 · 0.0276 |
| orchestra_sender | grenoble16_dgrm | 19/30 [0.46, 0.79] | 0.848 · 1.04 · 0.0514 | 0.950 · 0.87 · 0.0444 |
| orchestra_sender | grenoble16_udgm | 5/10 [0.22, 0.78] | 0.909 · 0.82 · 0.0505 | 0.971 · 0.72 · 0.0481 |
| orchestra_sender | tree16_v3 | 0/10 [0.00, 0.22] | 1.003 · 0.27 · 0.0424 | 1.003 · 0.27 · 0.0424 |
| orchestra_link | grenoble16_dgrm | 16/30 [0.36, 0.70] | 0.889 · 0.50 · 0.0462 | 0.938 · 0.47 · 0.0453 |
| orchestra_link | grenoble16_udgm | 5/10 [0.22, 0.78] | 0.904 · 0.53 · 0.0490 | 0.940 · 0.50 · 0.0488 |
| orchestra_link | tree16_v3 | 0/10 [0.00, 0.22] | 1.002 · 0.21 · 0.0424 | 1.002 · 0.21 · 0.0424 |

## R3_heavy

| Scheduler | Scenario | k/n not healthy | all runs: PDR · lat · DC | healthy: PDR · lat · DC |
|---|---|---|---|---|
| minimal | grenoble16_dgrm | 30/30 (26 nf) [0.92, 1.00] | 0.125 · 24.99 · 0.0688 | — · — · — |
| minimal | grenoble16_udgm | 10/10 (10 nf) [0.78, 1.00] | 0.062 · 33.89 · 0.0947 | — · — · — |
| minimal | tree16_v3 | 10/10 [0.78, 1.00] | 0.149 · 18.35 · 0.2144 | — · — · — |
| orchestra | grenoble16_dgrm | 30/30 [0.92, 1.00] | 0.493 · 0.62 · 0.0480 | — · — · — |
| orchestra | grenoble16_udgm | 10/10 [0.78, 1.00] | 0.515 · 0.60 · 0.0458 | — · — · — |
| orchestra | grenoble16_dgrm_fix3355 | 0/10 [0.00, 0.22] | 0.996 · 0.67 · 0.0284 | 0.996 · 0.67 · 0.0284 |
| orchestra | tree16_v3 | 0/10 [0.00, 0.22] | 1.000 · 0.35 · 0.0277 | 1.000 · 0.35 · 0.0277 |
| orchestra_sender | grenoble16_dgrm | 24/30 [0.63, 0.91] | 0.802 · 1.70 · 0.0519 | 0.937 · 0.94 · 0.0456 |
| orchestra_sender | grenoble16_udgm | 9/10 [0.62, 0.99] | 0.816 · 1.37 · 0.0505 | 0.952 · 1.05 · 0.0521 |
| orchestra_sender | tree16_v3 | 0/10 [0.00, 0.22] | 1.000 · 0.27 · 0.0425 | 1.000 · 0.27 · 0.0425 |
| orchestra_link | grenoble16_dgrm | 18/30 [0.42, 0.76] | 0.869 · 0.55 · 0.0474 | 0.943 · 0.51 · 0.0454 |
| orchestra_link | grenoble16_udgm | 4/10 [0.15, 0.70] | 0.911 · 0.49 · 0.0491 | 0.942 · 0.47 · 0.0481 |
| orchestra_link | tree16_v3 | 0/10 [0.00, 0.22] | 1.000 · 0.21 · 0.0425 | 1.000 · 0.21 · 0.0425 |

