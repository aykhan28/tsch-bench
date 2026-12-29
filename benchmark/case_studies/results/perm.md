# Orchestra over random node numberings (tree16_v3, Cooja, seeds 3001, 3002, 3003 per numbering)

## R1_light: 10 numberings, 90 runs, 2 cells with an unhealthy run

| Scheduler | published | median [p10, p90] over numberings | min–max | numberings faster than published | DC published / range |
|---|---|---|---|---|---|
| Orchestra RB | 0.315 s | 0.246 [0.223, 0.279] s | 0.208–0.299 s | 10 of 10 | 2.76% / 2.76–2.76% |
| Orchestra SB | 0.268 s | 0.217 [0.201, 0.224] s | 0.201–0.229 s | 10 of 10 | 4.24% / 4.24–4.24% |
| Orchestra link-based | 0.212 s | 0.234 [0.211, 0.253] s | 0.199–0.253 s | 1 of 10 | 4.24% / 4.24–4.24% |

Order (leaderboard key, PDR at 1%; published: link-based > SB > RB): SB > link-based > RB 6; SB > RB > link-based 3; link-based > SB > RB 1

Faster in how many numberings: rb<sb 0, rb<link 2, sb<rb 10, sb<link 9, link<rb 8, link<sb 1

Unhealthy: perm 3 link {'healthy': 2, 'not_formed': 1}; perm 8 rb {'collapsed': 1, 'healthy': 2}

