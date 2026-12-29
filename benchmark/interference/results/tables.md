# Foreign 802.15.4 traffic in Cooja (tree16_v3, v2 rule)

One interferer of PAN 0xb56d at the centroid of the network, Poisson frames of 90 B on the four TSCH channels, no CCA. Rate 0 = published benchmark runs. Seeds 3001-3010. Failed runs: 0.

Airtime per channel: 0 fps -> 0.0%, 20 fps -> 1.6%, 80 fps -> 6.3%, 320 fps -> 25.1%

## Table F-1: not healthy runs (k/n, Jeffreys 95%), healthy median latency [s], healthy median DC [%]

| Scheduler | Profile | 0 fps | 20 fps | 80 fps | 320 fps |
|---|---|---|---|---|---|
| 6TiSCH Minimal | R1_light | 4/10 (1 nf), 1.79 s, 0.99% | 7/10, 2.14 s, 0.99% | 8/10 (1 nf), 2.63 s, 0.99% | 10/10 (2 nf), — s, —% |
| 6TiSCH Minimal | R3_heavy | 10/10, — s, —% | 10/10 (1 nf), — s, —% | 10/10 (1 nf), — s, —% | 10/10 (5 nf), — s, —% |
| Orchestra RB | R1_light | 0/10, 0.32 s, 2.76% | 0/10, 0.33 s, 2.76% | 0/10, 0.36 s, 2.76% | 0/10, 0.41 s, 2.76% |
| Orchestra RB | R3_heavy | 0/10, 0.35 s, 2.77% | 0/10, 0.35 s, 2.77% | 0/10, 0.40 s, 2.77% | 1/10, 0.46 s, 2.78% |
| Orchestra SB | R1_light | 0/10, 0.27 s, 4.24% | 0/10, 0.28 s, 4.24% | 0/10, 0.32 s, 4.25% | 1/10 (1 nf), 0.43 s, 4.26% |
| Orchestra SB | R3_heavy | 0/10, 0.27 s, 4.25% | 0/10, 0.29 s, 4.25% | 0/10, 0.32 s, 4.26% | 1/10, 0.42 s, 4.27% |
| Orchestra link-based | R1_light | 0/10, 0.21 s, 4.24% | 0/10, 0.22 s, 4.24% | 0/10, 0.24 s, 4.25% | 2/10 (2 nf), 0.32 s, 4.26% |
| Orchestra link-based | R3_heavy | 0/10, 0.21 s, 4.25% | 0/10, 0.22 s, 4.25% | 0/10, 0.25 s, 4.26% | 1/10, 0.31 s, 4.27% |
| Static reference | R1_light | 0/10, 0.15 s, 3.49% | 0/10, 0.15 s, 3.50% | 0/10, 0.16 s, 3.50% | 0/10, 0.18 s, 3.52% |
| Static reference | R3_heavy | 0/10, 0.14 s, 3.50% | 0/10, 0.15 s, 3.51% | 0/10, 0.16 s, 3.52% | 0/10, 0.18 s, 3.53% |

## Table F-2: Cooja order (leaderboard key) per rate

| Profile | Rate | order, exact PDR | order, PDR at 1% |
|---|---|---|---|
| R1_light | 0 fps | Orchestra SB > Orchestra link-based > Orchestra RB > 6TiSCH Minimal | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| R1_light | 20 fps | Orchestra RB > Orchestra link-based > Orchestra SB > 6TiSCH Minimal | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| R1_light | 80 fps | Orchestra RB > Orchestra SB > Orchestra link-based > 6TiSCH Minimal | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| R1_light | 320 fps | Orchestra RB > Orchestra SB > Orchestra link-based > 6TiSCH Minimal | Orchestra RB > Orchestra SB > Orchestra link-based > 6TiSCH Minimal |
| R3_heavy | 0 fps | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| R3_heavy | 20 fps | Orchestra RB > Orchestra link-based > Orchestra SB > 6TiSCH Minimal | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| R3_heavy | 80 fps | Orchestra RB > Orchestra link-based > Orchestra SB > 6TiSCH Minimal | Orchestra link-based > Orchestra SB > Orchestra RB > 6TiSCH Minimal |
| R3_heavy | 320 fps | Orchestra link-based > Orchestra RB > Orchestra SB > 6TiSCH Minimal | Orchestra link-based > Orchestra RB > Orchestra SB > 6TiSCH Minimal |

## Table F-3: change against rate 0 (Fisher p on not-healthy counts; Mann-Whitney p on healthy latency)

| Scheduler | Profile | 20 fps | 80 fps | 320 fps |
|---|---|---|---|---|
| 6TiSCH Minimal | R1_light | p_k 0.37; lat x1.20 (p 0.55) | p_k 0.17; lat x1.47 (p —) | p_k 0.011; lat x— (p —) |
| 6TiSCH Minimal | R3_heavy | p_k 1; lat x— (p —) | p_k 1; lat x— (p —) | p_k 1; lat x— (p —) |
| Orchestra RB | R1_light | p_k 1; lat x1.05 (p 0.064) | p_k 1; lat x1.15 (p 0.00044) | p_k 1; lat x1.30 (p 0.00018) |
| Orchestra RB | R3_heavy | p_k 1; lat x1.01 (p 0.57) | p_k 1; lat x1.14 (p 0.0013) | p_k 1; lat x1.33 (p 0.00028) |
| Orchestra SB | R1_light | p_k 1; lat x1.04 (p 0.00033) | p_k 1; lat x1.19 (p 0.00018) | p_k 1; lat x1.58 (p 0.00028) |
| Orchestra SB | R3_heavy | p_k 1; lat x1.06 (p 0.00018) | p_k 1; lat x1.20 (p 0.00018) | p_k 1; lat x1.57 (p 0.00028) |
| Orchestra link-based | R1_light | p_k 1; lat x1.05 (p 0.00018) | p_k 1; lat x1.15 (p 0.00018) | p_k 0.47; lat x1.50 (p 4.6e-05) |
| Orchestra link-based | R3_heavy | p_k 1; lat x1.04 (p 0.00018) | p_k 1; lat x1.18 (p 0.00018) | p_k 1; lat x1.46 (p 0.00028) |
| Static reference | R1_light | p_k 1; lat x1.02 (p 0.045) | p_k 1; lat x1.07 (p 0.00018) | p_k 1; lat x1.22 (p 0.00018) |
| Static reference | R3_heavy | p_k 1; lat x1.03 (p 0.076) | p_k 1; lat x1.09 (p 0.00018) | p_k 1; lat x1.22 (p 0.00018) |
