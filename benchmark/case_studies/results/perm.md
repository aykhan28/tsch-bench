# Orchestra over random node numberings (tree16_v3, Cooja, R1_light, seeds 3001, 3002, 3003)

10 permutations; every run healthy: False.

| Scheduler | default hash | min / median / max over permutations | default's rank (1 = fastest) |
|---|---|---|---|
| Orchestra RB | 0.315 s | 0.208 / 0.246 / 0.299 s | 11 of 11 |
| Orchestra SB | 0.268 s | 0.201 / 0.217 / 0.229 s | 11 of 11 |
| Orchestra link-based | 0.212 s | 0.199 / 0.234 / 0.253 s | 2 of 11 |

Order (leaderboard key, PDR at 1%) per permutation:

- SB > link-based > RB: 6 of 10
- SB > RB > link-based: 3 of 10
- link-based > SB > RB: 1 of 10

Pairwise, number of permutations where the first is faster: rb<sb 0, rb<link 2, sb<link 9
