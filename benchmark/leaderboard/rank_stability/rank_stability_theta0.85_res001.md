# Leaderboard rank stability (Cooja, seed bootstrap B = 2000, healthy PDR compared at 0.01, theta = 0.85)

## t_deep_20n/R1_light

Seeds per scheduler: orchestra 5, minimal 5. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | collapse | P 0.00 / 1.00 | 0.00794 |

## t_deep_20n/R3_heavy

Seeds per scheduler: orchestra 5, minimal 5. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | collapse | P 0.00 / 1.00 | 0.00794 |

## t_dense_24n/R1_light

Seeds per scheduler: orchestra 5, minimal 5. Probability that a seed resample gives exactly the order of the full data: **0.92**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.08 | 0.92 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | collapse | P 0.60 / 1.00 | 0.444 |

## t_dense_24n/R3_heavy

Seeds per scheduler: orchestra 5, minimal 5. Probability that a seed resample gives exactly the order of the full data: **0.99**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.01 | 0.99 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | collapse | P 0.40 / 1.00 | 0.167 |

## t_small_10n/R1_light

Seeds per scheduler: orchestra 5, minimal 5. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | latency | lat 0.231 / 0.880 s | 0.0238 |

## t_small_10n/R3_heavy

Seeds per scheduler: orchestra 5, minimal 5. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | latency | lat 0.240 / 1.541 s | 0.0238 |

## tree16_v3/R1_light

Seeds per scheduler: orchestra_link 10, orchestra_sender 10, orchestra 10, minimal 10. Probability that a seed resample gives exactly the order of the full data: **0.95**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 0.96 | 0.00 | 0.04 | 0.00 |
| orchestra_sender | 2 | 0.04 | 0.95 | 0.00 | 0.00 |
| orchestra | 3 | 0.00 | 0.05 | 0.95 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.211 / 0.270 s | 0.00329 |
| orchestra_sender > orchestra | latency | lat 0.270 / 0.316 s | 0.00329 |
| orchestra > minimal | collapse | P 0.00 / 0.40 | 1 |

## tree16_v3/R2_mod

Seeds per scheduler: orchestra_link 10, orchestra_sender 10, orchestra 10, minimal 10. Probability that a seed resample gives exactly the order of the full data: **0.92**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 0.97 | 0.00 | 0.03 | 0.00 |
| orchestra_sender | 2 | 0.03 | 0.92 | 0.05 | 0.00 |
| orchestra | 3 | 0.00 | 0.08 | 0.92 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.212 / 0.269 s | 0.00219 |
| orchestra_sender > orchestra | latency | lat 0.269 / 0.336 s | 0.00219 |
| orchestra > minimal | collapse | P 0.00 / 0.80 | 0.00643 |

## tree16_v3/R3_heavy

Seeds per scheduler: orchestra_link 10, orchestra_sender 10, orchestra 10, minimal 10. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 1.00 | 0.00 | 0.00 | 0.00 |
| orchestra_sender | 2 | 0.00 | 1.00 | 0.00 | 0.00 |
| orchestra | 3 | 0.00 | 0.00 | 1.00 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.214 / 0.269 s | 0.00164 |
| orchestra_sender > orchestra | latency | lat 0.269 / 0.346 s | 0.00164 |
| orchestra > minimal | collapse | P 0.00 / 1.00 | 0.00013 |

