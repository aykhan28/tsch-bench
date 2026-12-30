# Testbed (FIT IoT-LAB M3, Grenoble) vs Cooja twin

Not healthy k/n [Jeffreys 95 %] under the v2 rule (nf = not formed); p = Fisher's exact test of the testbed
against that column. Twin = Cooja twin of the same 16 nodes (`docs/COOJA_TWIN_GRENOBLE.md`): grenoble16_dgrm
for the pilot set (nodes 142), grenoble16_143_dgrm for the campaign set (nodes 143, m3-143 in place of m3-142).
Testbed hash = Orchestra cells from the boards' address bytes, as on the testbed. tree16_v3 Cooja = the
benchmark's regular 16-node tree.

## Outcome

| Scheduler | Profile | Nodes | Testbed | Twin | p | Twin, testbed hash | p | tree16_v3 Cooja |
|---|---|---|---|---|---|---|---|---|
| minimal | R1_light | 143 | 4/4 [0.56, 1.00] | 10/10 (3 nf) [0.78, 1.00] | 1.00 | — | — | 4/10 (1 nf) [0.15, 0.70] |
| minimal | R3_heavy | 143 | 4/4 [0.56, 1.00] | 10/10 (5 nf) [0.78, 1.00] | 1.00 | — | — | 10/10 [0.78, 1.00] |
| orchestra | R1_light | 143 | 1/4 [0.03, 0.72] | 10/10 [0.78, 1.00] | 0.01 | 9/10 [0.62, 0.99] | 0.04 | 0/10 [0.00, 0.22] |
| orchestra | R3_heavy | 143 | 2/4 [0.12, 0.88] | 10/10 [0.78, 1.00] | 0.07 | 10/10 [0.78, 1.00] | 0.07 | 0/10 [0.00, 0.22] |
| orchestra_fix3355 | R1_light | 143 | 0/2 [0.00, 0.67] | 0/10 [0.00, 0.22] | 1.00 | — | — | — |
| orchestra_fix3355 | R3_heavy | 143 | 0/2 [0.00, 0.67] | 0/10 [0.00, 0.22] | 1.00 | — | — | — |
| orchestra_link | R1_light | 143 | 0/5 [0.00, 0.38] | 7/10 [0.39, 0.91] | 0.03 | 2/10 [0.04, 0.50] | 0.52 | 0/10 [0.00, 0.22] |
| orchestra_link | R3_heavy | 143 | 0/4 [0.00, 0.44] | 6/10 [0.30, 0.85] | 0.08 | 7/10 [0.39, 0.91] | 0.07 | 0/10 [0.00, 0.22] |
| orchestra_sender | R1_light | 143 | 0/4 [0.00, 0.44] | 4/10 [0.15, 0.70] | 0.25 | 6/10 [0.30, 0.85] | 0.08 | 0/10 [0.00, 0.22] |
| orchestra_sender | R3_heavy | 143 | 0/4 [0.00, 0.44] | 7/10 [0.39, 0.91] | 0.07 | 6/10 [0.30, 0.85] | 0.08 | 0/10 [0.00, 0.22] |

## Medians over all runs: PDR against the offered load · latency [s] · duty cycle

| Scheduler | Profile | Nodes | Testbed | Twin | Twin, testbed hash | tree16_v3 Cooja |
|---|---|---|---|---|---|---|
| minimal | R1_light | 143 | 0.388 · 13.91 · 0.0232 | 0.150 · 27.70 · 0.0572 | — | 0.993 · 2.40 · 0.0099 |
| minimal | R3_heavy | 143 | 0.221 · 15.44 · 0.0297 | 0.129 · 19.18 · 0.1204 | — | 0.149 · 18.35 · 0.2144 |
| orchestra | R1_light | 143 | 0.949 · 0.18 · 0.0218 | 0.679 · 0.49 · 0.0307 | 0.684 · 0.40 · 0.0350 | 1.002 · 0.32 · 0.0276 |
| orchestra | R3_heavy | 143 | 0.889 · 0.18 · 0.0221 | 0.523 · 0.52 · 0.0382 | 0.672 · 0.50 · 0.0401 | 1.000 · 0.35 · 0.0277 |
| orchestra_fix3355 | R1_light | 143 | 1.012 · 0.17 · 0.0218 | 0.990 · 0.47 · 0.0280 | — | — |
| orchestra_fix3355 | R3_heavy | 143 | 1.002 · 0.17 · 0.0220 | 0.974 · 0.49 · 0.0292 | — | — |
| orchestra_link | R1_light | 143 | 1.012 · 0.25 · 0.0304 | 0.870 · 0.71 · 0.0476 | 0.926 · 0.73 · 0.0447 | 1.002 · 0.21 · 0.0424 |
| orchestra_link | R3_heavy | 143 | 1.000 · 0.22 · 0.0310 | 0.891 · 0.71 · 0.0452 | 0.885 · 0.77 · 0.0465 | 1.000 · 0.21 · 0.0425 |
| orchestra_sender | R1_light | 143 | 1.015 · 0.27 · 0.0320 | 0.916 · 1.11 · 0.0483 | 0.865 · 1.10 · 0.0459 | 1.003 · 0.27 · 0.0424 |
| orchestra_sender | R3_heavy | 143 | 1.001 · 0.26 · 0.0314 | 0.871 · 1.29 · 0.0493 | 0.885 · 1.05 · 0.0444 | 1.000 · 0.27 · 0.0425 |

## Medians over healthy runs: PDR against the offered load · latency [s] · duty cycle

| Scheduler | Profile | Nodes | Testbed | Twin | Twin, testbed hash | tree16_v3 Cooja |
|---|---|---|---|---|---|---|
| minimal | R1_light | 143 | — · — · — | — · — · — | — | 1.000 · 1.79 · 0.0099 |
| minimal | R3_heavy | 143 | — · — · — | — · — · — | — | — · — · — |
| orchestra | R1_light | 143 | 0.950 · 0.17 · 0.0218 | — · — · — | 0.913 · 0.38 · 0.0286 | 1.002 · 0.32 · 0.0276 |
| orchestra | R3_heavy | 143 | 0.917 · 2.88 · 0.0220 | — · — · — | — · — · — | 1.000 · 0.35 · 0.0277 |
| orchestra_fix3355 | R1_light | 143 | 1.012 · 0.17 · 0.0218 | 0.990 · 0.47 · 0.0280 | — | — |
| orchestra_fix3355 | R3_heavy | 143 | 1.002 · 0.17 · 0.0220 | 0.974 · 0.49 · 0.0292 | — | — |
| orchestra_link | R1_light | 143 | 1.012 · 0.25 · 0.0304 | 0.954 · 0.64 · 0.0446 | 0.935 · 0.71 · 0.0446 | 1.002 · 0.21 · 0.0424 |
| orchestra_link | R3_heavy | 143 | 1.000 · 0.22 · 0.0310 | 0.922 · 0.64 · 0.0444 | 0.938 · 0.66 · 0.0440 | 1.000 · 0.21 · 0.0425 |
| orchestra_sender | R1_light | 143 | 1.015 · 0.27 · 0.0320 | 0.945 · 0.85 · 0.0452 | 0.937 · 0.91 · 0.0444 | 1.003 · 0.27 · 0.0424 |
| orchestra_sender | R3_heavy | 143 | 1.001 · 0.26 · 0.0314 | 0.926 · 1.07 · 0.0457 | 0.915 · 0.91 · 0.0416 | 1.000 · 0.27 · 0.0425 |

## Testbed runs

| Scheduler | Profile | Nodes | experiment | rep | state | PDR vs offered | latency [s] | duty cycle |
|---|---|---|---|---|---|---|---|---|
| minimal | R1_light | 143 | 467387 | 1 | collapsed | 0.489 | 12.85 | 0.0249 |
| minimal | R1_light | 143 | 467453 | 2 | collapsed | 0.274 | 14.67 | 0.0193 |
| minimal | R1_light | 143 | 467453 | 3 | collapsed | 0.571 | 13.15 | 0.0216 |
| minimal | R1_light | 143 | 467453 | 4 | collapsed | 0.287 | 15.01 | 0.0353 |
| minimal | R3_heavy | 143 | 467387 | 1 | collapsed | 0.217 | 10.72 | 0.0254 |
| minimal | R3_heavy | 143 | 467453 | 2 | collapsed | 0.209 | 20.16 | 0.0340 |
| minimal | R3_heavy | 143 | 467453 | 3 | collapsed | 0.248 | 9.91 | 0.0220 |
| minimal | R3_heavy | 143 | 467453 | 4 | collapsed | 0.224 | 21.83 | 0.0360 |
| orchestra | R1_light | 143 | 467387 | 1 | collapsed | 0.851 | 0.20 | 0.0218 |
| orchestra | R1_light | 143 | 467387 | 2 | healthy | 0.954 | 0.16 | 0.0218 |
| orchestra | R1_light | 143 | 467453 | 3 | healthy | 0.947 | 0.19 | 0.0218 |
| orchestra | R1_light | 143 | 467453 | 4 | healthy | 0.950 | 0.17 | 0.0218 |
| orchestra | R3_heavy | 143 | 467387 | 1 | collapsed | 0.865 | 0.17 | 0.0222 |
| orchestra | R3_heavy | 143 | 467387 | 2 | healthy | 0.913 | 0.18 | 0.0221 |
| orchestra | R3_heavy | 143 | 467453 | 3 | healthy | 0.921 | 5.58 | 0.0219 |
| orchestra | R3_heavy | 143 | 467453 | 4 | collapsed | 0.738 | 0.17 | 0.0220 |
| orchestra_fix3355 | R1_light | 143 | 467453 | 1 | healthy | 1.009 | 0.16 | 0.0218 |
| orchestra_fix3355 | R1_light | 143 | 467453 | 2 | healthy | 1.015 | 0.18 | 0.0218 |
| orchestra_fix3355 | R3_heavy | 143 | 467453 | 1 | healthy | 1.002 | 0.19 | 0.0220 |
| orchestra_fix3355 | R3_heavy | 143 | 467453 | 2 | healthy | 1.002 | 0.16 | 0.0220 |
| orchestra_link | R1_light | 143 | 467387 | 1 | healthy | 1.012 | 0.25 | 0.0304 |
| orchestra_link | R1_light | 143 | 467453 | 2 | healthy | 1.012 | 0.24 | 0.0340 |
| orchestra_link | R1_light | 143 | 467453 | 3 | healthy | 1.012 | 0.31 | 0.0299 |
| orchestra_link | R1_light | 143 | 467453 | 4 | healthy | 1.015 | 0.20 | 0.0304 |
| orchestra_link | R1_light | 143 | 467453 | 5 | healthy | 0.991 | 0.25 | 0.0315 |
| orchestra_link | R3_heavy | 143 | 467387 | 1 | healthy | 1.002 | 0.20 | 0.0297 |
| orchestra_link | R3_heavy | 143 | 467453 | 2 | healthy | 0.998 | 0.26 | 0.0319 |
| orchestra_link | R3_heavy | 143 | 467453 | 3 | healthy | 0.997 | 0.20 | 0.0326 |
| orchestra_link | R3_heavy | 143 | 467453 | 4 | healthy | 1.005 | 0.23 | 0.0302 |
| orchestra_sender | R1_light | 143 | 467387 | 1 | healthy | 1.019 | 0.23 | 0.0318 |
| orchestra_sender | R1_light | 143 | 467387 | 2 | healthy | 1.012 | 0.32 | 0.0318 |
| orchestra_sender | R1_light | 143 | 467453 | 3 | healthy | 1.009 | 0.30 | 0.0321 |
| orchestra_sender | R1_light | 143 | 467453 | 4 | healthy | 1.019 | 0.24 | 0.0325 |
| orchestra_sender | R3_heavy | 143 | 467387 | 1 | healthy | 0.998 | 0.21 | 0.0300 |
| orchestra_sender | R3_heavy | 143 | 467387 | 2 | healthy | 1.002 | 0.24 | 0.0334 |
| orchestra_sender | R3_heavy | 143 | 467453 | 3 | healthy | 1.000 | 0.27 | 0.0306 |
| orchestra_sender | R3_heavy | 143 | 467453 | 4 | healthy | 1.002 | 0.30 | 0.0321 |
