# Leaderboard rank stability (Cooja, seed bootstrap B = 2000, healthy PDR compared at 0.01)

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

Seeds per scheduler: orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) |
|---|---|---|---|
| orchestra | 1 | 1.00 | 0.00 |
| minimal | 2 | 0.00 | 1.00 |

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

Seeds per scheduler: orchestra_link 30, orchestra_sender 30, orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 1.00 | 0.00 | 0.00 | 0.00 |
| orchestra_sender | 2 | 0.00 | 1.00 | 0.00 | 0.00 |
| orchestra | 3 | 0.00 | 0.00 | 1.00 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.211 / 0.268 s | 5.44e-10 |
| orchestra_sender > orchestra | latency | lat 0.268 / 0.324 s | 5.44e-10 |
| orchestra > minimal | collapse | P 0.00 / 0.43 | 0.000556 |

## tree16_v3/R2_mod

Seeds per scheduler: orchestra_link 30, orchestra_sender 30, orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 1.00 | 0.00 | 0.00 | 0.00 |
| orchestra_sender | 2 | 0.00 | 1.00 | 0.00 | 0.00 |
| orchestra | 3 | 0.00 | 0.00 | 1.00 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.212 / 0.269 s | 4.53e-10 |
| orchestra_sender > orchestra | latency | lat 0.269 / 0.331 s | 4.53e-10 |
| orchestra > minimal | collapse | P 0.00 / 0.90 | 1.66e-12 |

## tree16_v3/R3_heavy

Seeds per scheduler: orchestra_link 30, orchestra_sender 30, orchestra 30, minimal 30. Probability that a seed resample gives exactly the order of the full data: **1.00**.

| Scheduler | Rank (all seeds) | P(rank 1) | P(rank 2) | P(rank 3) | P(rank 4) |
|---|---|---|---|---|---|
| orchestra_link | 1 | 1.00 | 0.00 | 0.00 | 0.00 |
| orchestra_sender | 2 | 0.00 | 1.00 | 0.00 | 0.00 |
| orchestra | 3 | 0.00 | 0.00 | 1.00 | 0.00 |
| minimal | 4 | 0.00 | 0.00 | 0.00 | 1.00 |

| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |
|---|---|---|---|
| orchestra_link > orchestra_sender | latency | lat 0.214 / 0.270 s | 2.72e-10 |
| orchestra_sender > orchestra | latency | lat 0.270 / 0.347 s | 2.72e-10 |
| orchestra > minimal | collapse | P 0.00 / 1.00 | 2.03e-16 |

