# Numbering check beyond Cooja/tree16

Lead rule (fixed before these runs): faster in >= 17 of 20 numberings.

## 6TiSCH Simulator, tree16_v3, R1_light (pairs over 20 complete numberings)

| Variant | published (healthy runs) | median [p10, p90] over numberings | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB (Contiki hash) | 0.347 s (3/3) | 0.287 [0.236, 0.335] s | 18 of 20 | 0.95 | 2.12–2.12% | 0 of 60 |
| RB (published SAX hash) | 0.183 s (3/3) | 0.284 [0.239, 0.302] s | 0 of 20 | – | 2.12–2.13% | 9 of 60 | no healthy run in numbering(s) 1, 13, 15 |
| SB | 0.285 s (3/3) | 0.224 [0.214, 0.237] s | 20 of 20 | 0.96 | 1.94–1.95% | 0 of 60 |
| link-based | 0.219 s (3/3) | 0.243 [0.218, 0.267] s | 2 of 20 | – | 1.93–1.95% | 0 of 60 |

Pairs (faster in how many): rbc<rbs 9, rbc<sb 0, rbc<link 4, rbs<sb 2, rbs<link 3, sb<link 16
Lead: rbc vs rbs → tie, rbc vs sb → sb, rbc vs link → tie, rbs vs sb → sb, rbs vs link → link, sb vs link → tie

Same numbering, Cooja vs 6TiSCH latency, Spearman: RB (Contiki hash) 0.89 (n=20), SB 0.85 (n=20), link-based 0.97 (n=20)

## 6TiSCH Simulator, tree16_v3, R2_mod (pairs over 0 complete numberings)

| Variant | published (healthy runs) | median [p10, p90] over numberings | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB (Contiki hash) | 0.380 s (3/3) | 0.302 [0.302, 0.302] s | 1 of 1 | – | 2.13–2.13% | 0 of 3 |
| RB (published SAX hash) | 0.247 s (3/3) | 0.284 [0.284, 0.284] s | 0 of 1 | – | 2.13–2.13% | 0 of 3 |
| SB | 0.283 s (3/3) | 0.215 [0.215, 0.215] s | 1 of 1 | – | 1.95–1.95% | 0 of 3 |

Pairs (faster in how many): rbc<rbs 0, rbc<sb 0, rbc<link 0, rbs<sb 0, rbs<link 0, sb<link 0
Lead: rbc vs rbs → tie, rbc vs sb → tie, rbc vs link → tie, rbs vs sb → tie, rbs vs link → tie, sb vs link → tie

## 6TiSCH Simulator, tree16_v3, R3_heavy (pairs over 20 complete numberings)

| Variant | published (healthy runs) | median [p10, p90] over numberings | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB (Contiki hash) | 0.408 s (3/3) | 0.317 [0.287, 0.358] s | 20 of 20 | 0.72 | 2.14–2.14% | 0 of 60 |
| RB (published SAX hash) | 0.224 s (3/3) | 0.301 [0.270, 0.334] s | 0 of 20 | – | 2.14–2.15% | 9 of 60 | no healthy run in numbering(s) 1, 13, 15 |
| SB | 0.281 s (3/3) | 0.226 [0.211, 0.240] s | 20 of 20 | 0.97 | 1.96–1.96% | 0 of 60 |
| link-based | 0.224 s (3/3) | 0.247 [0.224, 0.266] s | 2 of 20 | – | 1.95–1.97% | 0 of 60 |

Pairs (faster in how many): rbc<rbs 8, rbc<sb 0, rbc<link 0, rbs<sb 0, rbs<link 1, sb<link 17
Lead: rbc vs rbs → tie, rbc vs sb → sb, rbc vs link → link, rbs vs sb → sb, rbs vs link → link, sb vs link → sb

Same numbering, Cooja vs 6TiSCH latency, Spearman: RB (Contiki hash) 0.63 (n=20), SB 0.95 (n=20), link-based 0.91 (n=20)

## Cooja, t_small_10n/R1_light (pairs over 1 complete numberings)

Model wait per relay hop, published vs median over numberings: RB 15.0 vs 8.4, SB 13.4 vs 7.1 slots.

| Variant | published (healthy runs) | median [p10, p90] over numberings | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB | 0.225 s (3/3) | 0.171 [0.146, 0.204] s | 20 of 20 | 0.98 | 2.75–2.75% | 0 of 60 |
| SB | 0.211 s (3/3) | 0.144 [0.136, 0.151] s | 2 of 2 | – | 3.90–3.90% | 0 of 6 |
| link-based | 0.152 s (3/3) | 0.191 [0.191, 0.191] s | 0 of 1 | – | 3.89–3.89% | 0 of 3 |

Pairs (faster in how many): rb<sb 0, rb<link 1, sb<link 1
Lead: rb vs sb → tie, rb vs link → tie, sb vs link → tie

## Cooja, t_dense_24n/R1_light (pairs over 1 complete numberings)

Model wait per relay hop, published vs median over numberings: RB 11.6 vs 8.7, SB 9.5 vs 8.9 slots.

| Variant | published (healthy runs) | median [p10, p90] over numberings | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB | 0.243 s (1/3) | 0.216 [0.204, 0.241] s | 17 of 20 | 0.50 | 2.74–2.76% | 27 of 60 | no healthy run in numbering(s) 15 |
| SB | 0.189 s (3/3) | 0.193 [0.193, 0.193] s | 0 of 1 | – | 3.94–3.94% | 0 of 3 |
| link-based | 0.215 s (3/3) | 0.174 [0.174, 0.174] s | 1 of 1 | – | 4.00–4.00% | 0 of 3 |

Pairs (faster in how many): rb<sb 0, rb<link 0, sb<link 0
Lead: rb vs sb → tie, rb vs link → tie, sb vs link → tie

## Cooja, t_deep_20n/R1_light (pairs over 0 complete numberings)

Model wait per relay hop, published vs median over numberings: RB 15.1 vs 8.5, SB 14.5 vs 8.2 slots.

| Variant | published (healthy runs) | median [p10, p90] over numberings | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB | 0.504 s (3/3) | 0.326 [0.269, 0.378] s | 20 of 20 | 0.98 | 2.76–2.76% | 2 of 60 |
| SB | 0.470 s (3/3) | 0.360 [0.360, 0.360] s | 1 of 1 | – | 4.21–4.21% | 0 of 3 |

Pairs (faster in how many): rb<sb 0, rb<link 0, sb<link 0
Lead: rb vs sb → tie, rb vs link → tie, sb vs link → tie

