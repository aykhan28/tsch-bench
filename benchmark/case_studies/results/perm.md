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

## R2_mod: 20 numberings, 180 runs, 7 cells with an unhealthy run

| Scheduler | published | median [p10, p90] over numberings | min–max | numberings faster than published | DC published / range |
|---|---|---|---|---|---|
| Orchestra RB | 0.347 s | 0.241 [0.204, 0.294] s | 0.186–0.310 s | 20 of 20 | 2.76% / 2.76–2.76% |
| Orchestra SB | 0.269 s | 0.214 [0.199, 0.226] s | 0.183–0.231 s | 20 of 20 | 4.25% / 4.25–4.25% |
| Orchestra link-based | 0.209 s | 0.234 [0.208, 0.255] s | 0.178–0.271 s | 2 of 20 | 4.23% / 4.23–4.25% |

Order (leaderboard key, PDR at 1%; published: SB > RB > link-based): SB > link-based > RB 7; SB > RB > link-based 6; RB > SB > link-based 2; RB > link-based > SB 2; link-based > RB > SB 2; link-based > SB > RB 1

Faster in how many numberings: rb<sb 3, rb<link 6, sb<rb 17, sb<link 17, link<rb 14, link<sb 3

Unhealthy: perm 3 link {'healthy': 2, 'not_formed': 1}; perm 7 sb {'collapsed': 1, 'healthy': 2}; perm 7 link {'healthy': 2, 'not_formed': 1}; perm 8 link {'collapsed': 1, 'healthy': 2}; perm 10 sb {'healthy': 2, 'not_formed': 1}; perm 11 sb {'healthy': 2, 'not_formed': 1}; perm 14 sb {'healthy': 2, 'not_formed': 1}

## R3_heavy: 20 numberings, 180 runs, 1 cells with an unhealthy run

| Scheduler | published | median [p10, p90] over numberings | min–max | numberings faster than published | DC published / range |
|---|---|---|---|---|---|
| Orchestra RB | 0.338 s | 0.265 [0.218, 0.305] s | 0.199–0.327 s | 20 of 20 | 2.77% / 2.77–2.77% |
| Orchestra SB | 0.269 s | 0.212 [0.203, 0.225] s | 0.181–0.228 s | 20 of 20 | 4.25% / 4.25–4.25% |
| Orchestra link-based | 0.214 s | 0.236 [0.219, 0.260] s | 0.182–0.280 s | 2 of 20 | 4.25% / 4.24–4.25% |

Order (leaderboard key, PDR at 1%; published: link-based > SB > RB): SB > link-based > RB 12; SB > RB > link-based 3; link-based > SB > RB 2; RB > link-based > SB 2; link-based > RB > SB 1

Faster in how many numberings: rb<sb 1, rb<link 5, sb<rb 19, sb<link 18, link<rb 15, link<sb 2

Unhealthy: perm 10 sb {'healthy': 2, 'collapsed': 1}

## Mechanism check: measured latency vs. the parameter-free wait model

| Profile / scheduler | points | Spearman | slope (s per slot) | R² |
|---|---|---|---|---|
| R1_light/rb | 23 | 0.95 | 0.0132 | 0.93 |
| R1_light/sb | 23 | 0.95 | 0.0139 | 0.98 |
| R2_mod/rb | 23 | 0.93 | 0.0148 | 0.91 |
| R2_mod/sb | 23 | 0.97 | 0.0144 | 0.99 |
| R3_heavy/rb | 23 | 0.93 | 0.0131 | 0.93 |
| R3_heavy/sb | 23 | 0.99 | 0.0141 | 0.99 |

