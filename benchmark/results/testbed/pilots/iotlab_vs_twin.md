# Testbed (FIT IoT-LAB M3, Grenoble) vs Cooja twin

Not healthy k/n [Jeffreys 95 %] under the v2 rule (nf = not formed); p = Fisher's exact test of the testbed
against that column. Twin = Cooja twin of the same 16 nodes (`docs/COOJA_TWIN_GRENOBLE.md`): grenoble16_dgrm
for the pilot set (nodes 142), grenoble16_143_dgrm for the campaign set (nodes 143, m3-143 in place of m3-142).
Testbed hash = Orchestra cells from the boards' address bytes, as on the testbed. tree16_v3 Cooja = the
benchmark's regular 16-node tree.

## Outcome

| Scheduler | Profile | Nodes | Testbed | Twin | p | Twin, testbed hash | p | tree16_v3 Cooja |
|---|---|---|---|---|---|---|---|---|
| minimal | R1_light | 142 | 1/1 [0.15, 1.00] | 30/30 (5 nf) [0.92, 1.00] | 1.00 | — | — | 4/10 (1 nf) [0.15, 0.70] |
| orchestra | R1_light | 142 | 1/1 [0.15, 1.00] | 29/30 [0.85, 1.00] | 1.00 | 10/10 [0.78, 1.00] | 1.00 | 0/10 [0.00, 0.22] |

## Medians over all runs: PDR against the offered load · latency [s] · duty cycle

| Scheduler | Profile | Nodes | Testbed | Twin | Twin, testbed hash | tree16_v3 Cooja |
|---|---|---|---|---|---|---|
| minimal | R1_light | 142 | 0.301 · 18.40 · 0.0233 | 0.150 · 25.76 · 0.0781 | — | 0.993 · 2.40 · 0.0099 |
| orchestra | R1_light | 142 | 0.882 · 0.17 · 0.0220 | 0.675 · 0.47 · 0.0297 | 0.651 · 0.49 · 0.0355 | 1.002 · 0.32 · 0.0276 |

## Medians over healthy runs: PDR against the offered load · latency [s] · duty cycle

| Scheduler | Profile | Nodes | Testbed | Twin | Twin, testbed hash | tree16_v3 Cooja |
|---|---|---|---|---|---|---|
| minimal | R1_light | 142 | — · — · — | — · — · — | — | 1.000 · 1.79 · 0.0099 |
| orchestra | R1_light | 142 | — · — · — | 0.913 · 0.45 · 0.0282 | — · — · — | 1.002 · 0.32 · 0.0276 |

## Testbed runs

| Scheduler | Profile | Nodes | experiment | rep | state | PDR vs offered | latency [s] | duty cycle |
|---|---|---|---|---|---|---|---|---|
| minimal | R1_light | 142 | 467263 | 0 | collapsed | 0.301 | 18.40 | 0.0233 |
| orchestra | R1_light | 142 | 467268 | 0 | collapsed | 0.882 | 0.17 | 0.0220 |
