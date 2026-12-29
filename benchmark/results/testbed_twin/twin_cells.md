# Cooja twin of the Grenoble testbed: night-campaign cells

Not healthy k/n under the v2 rule [Jeffreys 95 %] (nf = not formed); medians of PDR against the offered load · latency [s] · duty cycle, over all runs and over the healthy runs. tree16_v3 = the benchmark's Cooja reference topology (10 seeds), for comparison.

## R1_light

| Scheduler | Scenario | k/n not healthy | all runs: PDR · lat · DC | healthy: PDR · lat · DC |
|---|---|---|---|---|
| minimal | grenoble16_dgrm | 30/30 (5 nf) [0.92, 1.00] | 0.150 · 25.76 · 0.0781 | — · — · — |
| minimal | grenoble16_udgm | 10/10 (10 nf) [0.78, 1.00] | 0.067 · 32.56 · 0.1088 | — · — · — |
| minimal | tree16_v3 | 4/10 (1 nf) [0.15, 0.70] | 0.993 · 2.40 · 0.0099 | 1.000 · 1.79 · 0.0099 |
| orchestra | grenoble16_dgrm | 29/30 [0.85, 1.00] | 0.675 · 0.47 · 0.0297 | 0.913 · 0.45 · 0.0282 |
| orchestra | grenoble16_udgm | 10/10 [0.78, 1.00] | 0.562 · 0.44 · 0.0322 | — · — · — |
| orchestra | tree16_v3 | 0/10 [0.00, 0.22] | 1.002 · 0.32 · 0.0276 | 1.002 · 0.32 · 0.0276 |
| orchestra_fix3355 | grenoble16_dgrm | 0/30 [0.00, 0.08] | 0.986 · 0.46 · 0.0281 | 0.986 · 0.46 · 0.0281 |
| orchestra_fix3355 | grenoble16_udgm | 0/10 [0.00, 0.22] | 1.002 · 0.48 · 0.0279 | 1.002 · 0.48 · 0.0279 |
| orchestra_sender | grenoble16_dgrm | 14/30 [0.30, 0.64] | 0.911 · 1.16 · 0.0459 | 0.937 · 0.95 · 0.0428 |
| orchestra_sender | grenoble16_udgm | 5/10 [0.22, 0.78] | 0.909 · 0.82 · 0.0505 | 0.971 · 0.72 · 0.0481 |
| orchestra_sender | tree16_v3 | 0/10 [0.00, 0.22] | 1.003 · 0.27 · 0.0424 | 1.003 · 0.27 · 0.0424 |
| orchestra_link | grenoble16_dgrm | 13/30 [0.27, 0.61] | 0.904 · 0.71 · 0.0436 | 0.923 · 0.61 · 0.0420 |
| orchestra_link | grenoble16_udgm | 5/10 [0.22, 0.78] | 0.904 · 0.53 · 0.0490 | 0.940 · 0.50 · 0.0488 |
| orchestra_link | tree16_v3 | 0/10 [0.00, 0.22] | 1.002 · 0.21 · 0.0424 | 1.002 · 0.21 · 0.0424 |

## R3_heavy

| Scheduler | Scenario | k/n not healthy | all runs: PDR · lat · DC | healthy: PDR · lat · DC |
|---|---|---|---|---|
| minimal | grenoble16_dgrm | 30/30 (10 nf) [0.92, 1.00] | 0.128 · 29.98 · 0.0811 | — · — · — |
| minimal | grenoble16_udgm | 10/10 (10 nf) [0.78, 1.00] | 0.062 · 33.89 · 0.0947 | — · — · — |
| minimal | tree16_v3 | 10/10 [0.78, 1.00] | 0.149 · 18.35 · 0.2144 | — · — · — |
| orchestra | grenoble16_dgrm | 29/30 [0.85, 1.00] | 0.574 · 0.52 · 0.0339 | 0.913 · 0.49 · 0.0289 |
| orchestra | grenoble16_udgm | 10/10 [0.78, 1.00] | 0.515 · 0.60 · 0.0458 | — · — · — |
| orchestra | tree16_v3 | 0/10 [0.00, 0.22] | 1.000 · 0.35 · 0.0277 | 1.000 · 0.35 · 0.0277 |
| orchestra_fix3355 | grenoble16_dgrm | 0/30 [0.00, 0.08] | 0.978 · 0.51 · 0.0289 | 0.978 · 0.51 · 0.0289 |
| orchestra_fix3355 | grenoble16_udgm | 0/10 [0.00, 0.22] | 0.992 · 0.56 · 0.0283 | 0.992 · 0.56 · 0.0283 |
| orchestra_sender | grenoble16_dgrm | 25/30 [0.67, 0.93] | 0.854 · 1.40 · 0.0481 | 0.921 · 0.94 · 0.0436 |
| orchestra_sender | grenoble16_udgm | 9/10 [0.62, 0.99] | 0.816 · 1.37 · 0.0505 | 0.952 · 1.05 · 0.0521 |
| orchestra_sender | tree16_v3 | 0/10 [0.00, 0.22] | 1.000 · 0.27 · 0.0425 | 1.000 · 0.27 · 0.0425 |
| orchestra_link | grenoble16_dgrm | 26/30 [0.71, 0.95] | 0.835 · 0.69 · 0.0471 | 0.917 · 0.62 · 0.0451 |
| orchestra_link | grenoble16_udgm | 4/10 [0.15, 0.70] | 0.911 · 0.49 · 0.0491 | 0.942 · 0.47 · 0.0481 |
| orchestra_link | tree16_v3 | 0/10 [0.00, 0.22] | 1.000 · 0.21 · 0.0425 | 1.000 · 0.21 · 0.0425 |

