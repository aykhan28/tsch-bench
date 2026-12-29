# Orchestra over random node numberings (tree16_v3, Cooja, seeds 3001, 3002, 3003 per numbering)

## R1_light: 20 numberings, 180 runs, 3 cells with an unhealthy run

| Scheduler | published | median [p10, p90] over numberings | min–max | numberings faster than published | DC published / range |
|---|---|---|---|---|---|
| Orchestra RB | 0.315 s | 0.237 [0.194, 0.278] s | 0.178–0.299 s | 20 of 20 | 2.76% / 2.76–2.76% |
| Orchestra SB | 0.268 s | 0.212 [0.200, 0.224] s | 0.179–0.229 s | 20 of 20 | 4.24% / 4.24–4.24% |
| Orchestra link-based | 0.212 s | 0.233 [0.211, 0.253] s | 0.174–0.263 s | 2 of 20 | 4.24% / 4.24–4.24% |

Order (leaderboard key, PDR at 1%; published: link-based > SB > RB): SB > link-based > RB 10; SB > RB > link-based 5; link-based > SB > RB 2; RB > SB > link-based 2; RB > link-based > SB 1

Faster in how many numberings: rb<sb 3, rb<link 6, sb<rb 17, sb<link 18, link<rb 14, link<sb 2

Unhealthy: perm 3 link {'healthy': 2, 'not_formed': 1}; perm 8 rb {'collapsed': 1, 'healthy': 2}; perm 11 link {'healthy': 2, 'not_formed': 1}

## Mechanism check: measured latency vs. the parameter-free wait model

| Profile / scheduler | points | Spearman | slope (s per slot) | R² |
|---|---|---|---|---|
| R1_light/rb | 23 | 0.95 | 0.0132 | 0.93 |
| R1_light/sb | 23 | 0.95 | 0.0139 | 0.98 |

