# Leaderboard rank stability (Cooja, seed bootstrap B = 2000, key as published, theta = 0.85)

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

Seeds per scheduler: orchestra 5, minimal 5. Probability that a seed resample gives exactly the order of the full data: **0.75**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 0.75 | 0.25 |
| minimal | 2 | 0.25 | 0.75 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | latency | lat 0.231 / 0.880 s | 0.0238 |

## t_small_10n/R3_heavy

Seeds per scheduler: orchestra 5, minimal 5. Probability that a seed resample gives exactly the order of the full data: **0.86**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 0.86 | 0.14 |
| minimal | 2 | 0.14 | 0.86 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | pdr_offered | PDR 1.0000 / 0.9972 | 0.901 |

## tree16_v3/R1_light

Seeds per scheduler: orchestra_sender 10, orchestra_link 10, orchestra 10, minimal 10. Probability that a seed resample gives exactly the order of the full data: **0.29**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_sender | 1 | 0.49 | 0.35 | 0.17 | 0.00 |
| orchestra_link | 2 | 0.38 | 0.38 | 0.25 | 0.00 |
| orchestra | 3 | 0.14 | 0.28 | 0.59 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_sender > orchestra_link | pdr_offered | PDR 1.0034 / 1.0017 | 1 |
| orchestra_link > orchestra | latency | lat 0.211 / 0.316 s | 0.00329 |
| orchestra > minimal | collapse | P 0.00 / 0.40 | 1 |

## tree16_v3/R2_mod

Seeds per scheduler: orchestra_sender 10, orchestra 10, orchestra_link 10, minimal 10. Probability that a seed resample gives exactly the order of the full data: **0.44**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_sender | 1 | 0.69 | 0.17 | 0.15 | 0.00 |
| orchestra | 2 | 0.09 | 0.51 | 0.40 | 0.00 |
| orchestra_link | 3 | 0.23 | 0.32 | 0.45 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_sender > orchestra | pdr_offered | PDR 1.0028 / 1.0006 | 1 |
| orchestra > orchestra_link | pdr_offered | PDR 1.0006 / 0.9994 | 1 |
| orchestra_link > minimal | collapse | P 0.00 / 0.80 | 0.00643 |

## tree16_v3/R3_heavy

Seeds per scheduler: orchestra_link 10, orchestra_sender 10, orchestra 10, minimal 10. Probability that a seed resample gives exactly the order of the full data: **0.49**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 0.61 | 0.28 | 0.11 | 0.00 |
| orchestra_sender | 2 | 0.17 | 0.54 | 0.29 | 0.00 |
| orchestra | 3 | 0.23 | 0.18 | 0.60 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.214 / 0.269 s | 0.00164 |
| orchestra_sender > orchestra | latency | lat 0.269 / 0.346 s | 0.00164 |
| orchestra > minimal | collapse | P 0.00 / 1.00 | 0.00013 |

