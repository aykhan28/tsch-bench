# Leaderboard rank stability (Cooja, seed bootstrap B = 2000, key as published)

## t_deep_20n/R1_light

Seeds per scheduler: orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | collapse | P 0.00 / 1.00 | 1.69e-17 |

## t_deep_20n/R3_heavy

Seeds per scheduler: orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | collapse | P 0.03 / 1.00 | 5.24e-16 |

## t_dense_24n/R1_light

Seeds per scheduler: orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | collapse | P 0.63 / 1.00 | 0.000319 |

## t_dense_24n/R3_heavy

Seeds per scheduler: orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | collapse | P 0.60 / 1.00 | 0.000124 |

## t_small_10n/R1_light

Seeds per scheduler: orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **0.74**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 0.74 | 0.26 |
| minimal | 2 | 0.26 | 0.74 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | latency | lat 0.231 / 0.824 s | 9.06e-11 |

## t_small_10n/R3_heavy

Seeds per scheduler: orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > minimal | latency | lat 0.242 / 1.191 s | 9.06e-11 |

## tree16_v3/R1_light

Seeds per scheduler: orchestra_link 30, orchestra_sender 30, orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **0.53**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 0.67 | 0.23 | 0.09 | 0.00 |
| orchestra_sender | 2 | 0.28 | 0.55 | 0.17 | 0.00 |
| orchestra | 3 | 0.05 | 0.22 | 0.73 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.211 / 0.268 s | 5.44e-10 |
| orchestra_sender > orchestra | latency | lat 0.268 / 0.324 s | 5.44e-10 |
| orchestra > minimal | collapse | P 0.00 / 0.43 | 0.000556 |

## tree16_v3/R2_mod

Seeds per scheduler: orchestra_link 30, orchestra_sender 30, orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **0.51**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 0.60 | 0.21 | 0.20 | 0.00 |
| orchestra_sender | 2 | 0.34 | 0.53 | 0.14 | 0.00 |
| orchestra | 3 | 0.07 | 0.27 | 0.67 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.212 / 0.269 s | 4.53e-10 |
| orchestra_sender > orchestra | pdr_offered | PDR 1.0028 / 1.0017 | 1 |
| orchestra > minimal | collapse | P 0.00 / 0.90 | 1.66e-12 |

## tree16_v3/R3_heavy

Seeds per scheduler: orchestra 30, orchestra_link 30, orchestra_sender 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **0.46**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra | 1 | 0.48 | 0.09 | 0.42 | 0.00 |
| orchestra_link | 2 | 0.45 | 0.49 | 0.06 | 0.00 |
| orchestra_sender | 3 | 0.06 | 0.42 | 0.52 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra > orchestra_link | pdr_offered | PDR 1.0009 / 1.0000 | 1 |
| orchestra_link > orchestra_sender | latency | lat 0.214 / 0.270 s | 2.72e-10 |
| orchestra_sender > minimal | collapse | P 0.00 / 1.00 | 2.03e-16 |

