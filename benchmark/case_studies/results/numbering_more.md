# Numbering check beyond Cooja/tree16

Lead rule (fixed before these runs): faster in >= 17 of 20 numberings.

## 6TiSCH Simulator, tree16_v3, R1_light (20 numberings)

| Variant | published | median [p10, p90] | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB (Contiki hash) | 0.347 s | 0.287 [0.236, 0.335] s | 18 of 20 | 0.95 | 2.12–2.12% | 0 of 60 |
| RB (published SAX hash) | 0.183 s | 0.284 [0.239, 0.302] s | 0 of 20 | – | 2.12–2.13% | 9 of 60 | no healthy run in numbering(s) 1, 13, 15 |
| SB | 0.285 s | 0.224 [0.214, 0.237] s | 20 of 20 | 0.96 | 1.94–1.95% | 0 of 60 |
| link-based | 0.219 s | 0.243 [0.218, 0.267] s | 2 of 20 | – | 1.93–1.95% | 0 of 60 |

Pairs (faster in how many): rbc<rbs 9, rbc<sb 0, rbc<link 4, rbs<sb 2, rbs<link 3, sb<link 16
Lead: rbc vs rbs → tie, rbc vs sb → sb, rbc vs link → tie, rbs vs sb → sb, rbs vs link → link, sb vs link → tie

Same numbering, Cooja vs 6TiSCH latency, Spearman: RB (Contiki hash) 0.89 (n=20), SB 0.85 (n=20), link-based 0.97 (n=20)

## Cooja, t_small_10n/R1_light (1 numberings)

Model wait per relay hop, published vs median over numberings: RB 15.0 vs 8.4, SB 13.4 vs 7.1 slots.

| Variant | published | median [p10, p90] | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB | 0.225 s | 0.176 [0.176, 0.176] s | 1 of 1 | 1.00 | 2.75–2.75% | 0 of 3 |
| SB | 0.211 s | 0.153 [0.153, 0.153] s | 1 of 1 | 1.00 | 3.90–3.90% | 0 of 3 |
| link-based | 0.152 s | 0.191 [0.191, 0.191] s | 0 of 1 | – | 3.89–3.89% | 0 of 3 |

Pairs (faster in how many): rb<sb 0, rb<link 1, sb<link 1
Lead: rb vs sb → tie, rb vs link → tie, sb vs link → tie

## Cooja, t_dense_24n/R1_light (1 numberings)

Model wait per relay hop, published vs median over numberings: RB 11.6 vs 8.7, SB 9.5 vs 8.9 slots.

| Variant | published | median [p10, p90] | faster than published | model Spearman | DC range | unhealthy |
|---|---|---|---|---|---|---|
| RB | 0.243 s | 0.215 [0.215, 0.215] s | 1 of 1 | 1.00 | 2.76–2.76% | 0 of 3 |
| SB | 0.189 s | 0.193 [0.193, 0.193] s | 0 of 1 | -1.00 | 3.94–3.94% | 0 of 3 |
| link-based | 0.215 s | 0.174 [0.174, 0.174] s | 1 of 1 | – | 4.00–4.00% | 0 of 3 |

Pairs (faster in how many): rb<sb 0, rb<link 0, sb<link 0
Lead: rb vs sb → tie, rb vs link → tie, sb vs link → tie

