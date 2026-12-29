# Cooja twin of the FIT IoT-LAB Grenoble testbed network

Date: 2026-12-28. Branch `cooja-twin-grenoble` (from `testbed-iotlab`). Tooling: `benchmark/testbed/twin/`.
Labels: `[VERIFIED]` = recomputed from the files named here, `[PROPOSED]` = a design choice, `[HYPOTHESIS]` = an
explanation not yet tested.

## 1. Why

The testbed runs (`docs/TESTBED_PLAN_IOTLAB.md`) use 16 M3 nodes in one Grenoble corridor, not the tree16_v3
geometry. A testbed cell can therefore differ from the tree16_v3 Cooja cell because of the topology alone. The twin
runs the same firmware on the testbed's own node positions, so that a testbed cell can be put next to a Cooja cell of
the same network.

## 2. What is the same and what differs

Same as tree16_v3 (`experiments/pilot_v3_3sim`): firmware (byte-identical copy), MAC, RPL, traffic profiles R1_light /
R3_heavy, 30 min runs with the 600–1770 s window, KPI parser (the tree16_v3 instance, as `score_testbed.py` uses),
collapse rule v2, and the submissions of the night campaign (`minimal`, `orchestra`, `orchestra_sender`,
`orchestra_link`), plus `orchestra_fix3355` (§5).

Different: node coordinates and the radio medium.

- **Nodes** (`grenoble16_nodes.json`): root m3-135, senders m3-138…171, in the Cooja id order of `to_cooja_log.py`
  (root → 1, senders → 2..16 by M3 number). `[VERIFIED]` Coordinates from the live IoT-LAB node list of 2026-12-28
  (`iotlab-status`, the file `pick_nodes.py` read; all 16 Alive). A first version used a public 2019 snapshot of the
  node list (openwsn-berkeley/mercator) with m3-138 placed from the corridor grid at (1.00, 13.83); the live list has
  the same coordinates for all 16 nodes. The corridor is 10.8 m long, nodes under the raised floor (z = −0.04 m).
- **Radio, main twin `grenoble16_dgrm`**: Cooja DirectedGraphMedium, one edge per ordered node pair with its own
  reception ratio (asymmetric), fitted to the two testbed pilots on these nodes (§3). Pairs below a ratio of 0.02 get
  no edge (no reception, no interference).
- **Radio, sensitivity twin `grenoble16_udgm`**: Cooja UDGM disk, 5 m range (reception ratio 1 at 0 m falling to 0.3 at
  5 m), interference 10 m. Range chosen by a grid against pilot 2 (§3).

## 3. Calibration

Data: pilot 2 (experiment 467263, Minimal, R1_light) and pilot 2b (467268, Orchestra RB, R1_light), one 30 min run
each on the same 16 nodes, converted with `to_cooja_log.py`.

`[VERIFIED]` What the pilots show about the links (`link_stats.py`):
- Frames were decoded up to 7.8 m away, and the reception share falls only slowly with distance (0.5 at < 1 m, about
  0.3 at 2–5 m, 0.2–0.4 at 5–8 m). A disk model does not describe this.
- Links are asymmetric. m3-145 is heard well by many nodes (0.70 at 3 m by the root), the root's frames reach it in
  0.06 of the cases.
- The same link looks very different under the two schedulers. m3-171 → m3-145 (7.8 m): 4 % of unicast attempts
  acknowledged under Minimal, 52 % under Orchestra. In Minimal's single shared cell most losses are collisions.

Fit (`calibrate_dgrm.py`). Targets per ordered pair (s, d):
1. the share of the frames s sent in broadcast cells (EB, DIO, DIS) that d logged as received, counted only while d was
   associated (not the bare PRR: it also contains collisions and half-duplex);
2. the unicast ACK success of s → d (links with at least 30 attempts), split equally between the two directions.
The twin is run with the same scheduler and load as each pilot (Minimal R1 and Orchestra RB R1, 10 seeds 9001–9010
each), the same statistics are measured in its logs, and each edge ratio is scaled by the geometric mean of the
target/twin ratios, capped at 1. Three rounds (`links_dgrm.json`, `iterations`).

`[VERIFIED]` Fit after the last round, broadcast share MAE / unicast ACK bias:

| Pilot | broadcast MAE | broadcast bias | unicast MAE | unicast bias |
|---|---|---|---|---|
| Minimal (pilot 2) | 0.078 | −0.050 | 0.138 | −0.133 |
| Orchestra RB (pilot 2b) | 0.044 | −0.004 | 0.267 | −0.267 |

34 of the 240 ratios end at 1.0, 143 pairs have an edge. The unicast bias does not close: links with ratio 1.0 in both
directions still get less ACK success in the twin than on the testbed (§4).

A first fit used pilot 2 and the broadcast share only (`links_dgrm_v1_pilot2only.json`; broadcast MAE 0.035 on pilot 2).
It matched Minimal's broadcast receptions better but was far too pessimistic for Orchestra: on pilot 2b it gave PDR 0.51
against 0.88, routed the far nodes over 4–5 hops against 2 on the testbed, and had a unicast bias of −0.42
(`validation_v1_pilot2b_dgrm.json`). Its campaign numbers are in the git history of this branch (commit 91f783f).

UDGM grid (pilot 2, broadcast target, 8 seeds; `udgm_fit.json`): 2/3/5/8/12 m give MAE 0.17/0.16/0.16/0.18/0.20.
5 m was taken. The per-link model fits 2–4 times better than any disk.

## 4. Validation against the pilots

`validate_twin.py`, last-round twin runs (10 seeds) against each pilot. Files: `validation_pilot2_dgrm.json`,
`validation_pilot2b_dgrm.json`. The links were fitted on these same runs, so this checks the KPIs and routes that the
fit did not target, not an independent run.

| | Pilot 2 Minimal R1 | DGRM twin, median [10–90 %] | Pilot 2b Orchestra RB R1 | DGRM twin |
|---|---|---|---|---|
| PDR against offered load | 0.30 | 0.16 [0.11–0.19] | 0.88 | 0.81 [0.48–0.87] |
| latency [s] | 18.4 | 24.3 [18.9–31.0] | 0.17 | 0.44 [0.36–0.55] |
| formed | 1.00 | 0.87 [0.72–0.93] | 1.00 | 1.00 |
| participation | 0.47 | 0.47 | 1.00 | 1.00 |
| duty cycle | 0.023 | 0.068 [0.033–0.077] | 0.022 | 0.030 [0.028–0.039] |
| v2 state | collapsed | 7 collapsed, 3 not formed | collapsed | 10/10 collapsed |
| hops of delivered packets (per-node means) | 1–2.2 | 1–2.5 | 1–2.5 | 1–3.3 |
| unicast ACK success, rank corr. | — | Spearman 0.80 | — | Spearman 0.88 |

`[VERIFIED]` The twin gets the state of both pilots right, the Orchestra PDR within 0.07, the routes (1–2 hops near
the root, 2–3 far away) and the order of link qualities. It is **harsher than the testbed**: Minimal delivers half as
much and spends 3 times the energy; under Orchestra latency is 2–3 times higher and some seeds lose far more packets
(10 % quantile 0.48).

`[HYPOTHESIS]` Cause: capture. In Cooja two frames that overlap at a receiver destroy each other; the M3's AT86RF231
usually keeps the stronger one. Supporting this: links fitted to 1.0 in both directions still get 0.3–0.5 less ACK
success in the twin than on the testbed, and dropping weak edges (thresholds 0.15 and 0.30 instead of 0.02) did not
help in the first fit. A capture-aware medium is not available in Cooja; adding one would be a simulator change.

## 5. Night-campaign cells in the twin

`[VERIFIED]` `benchmark/results/grenoble16_dgrm/<submission>/runs.jsonl` (30 seeds, 6001–6030) and
`benchmark/results/grenoble16_udgm/…` (10 seeds). Not healthy k/n (v2 rule), and medians over all runs of PDR
against the offered load · latency [s] · duty cycle. Jeffreys intervals and healthy-mode medians:
`benchmark/results/testbed_twin/twin_cells.md` (`summarize_twin.py`).

`orchestra_fix3355` = the `orchestra` submission built on Contiki-NG 0c5e78b9f with PR #3355 (commit 0ed1445,
`patches/contiki-ng-pr3355-0ed1445.patch`; the Cooja adapter and `build_iotlab.py` apply it through the submission's
`contiki_patch` key). Not ranked.

| Submission | Profile | DGRM twin (30) | UDGM twin (10) | tree16_v3 (10) |
|---|---|---|---|---|
| minimal | R1 | 30/30 (5 not formed) · 0.15 · 25.8 · 0.078 | 10/10 (10 nf) · 0.07 · 32.6 · 0.109 | 4/10 · 0.99 · 2.4 · 0.010 |
| minimal | R3 | 30/30 (10 nf) · 0.13 · 30.0 · 0.081 | 10/10 (10 nf) · 0.06 · 33.9 · 0.095 | 10/10 · 0.15 · 18.4 · 0.214 |
| orchestra | R1 | 29/30 · 0.68 · 0.47 · 0.030 | 10/10 · 0.56 · 0.44 · 0.032 | 0/10 · 1.00 · 0.32 · 0.028 |
| orchestra | R3 | 29/30 · 0.57 · 0.52 · 0.034 | 10/10 · 0.52 · 0.60 · 0.046 | 0/10 · 1.00 · 0.35 · 0.028 |
| orchestra_fix3355 | R1 | 0/30 · 0.99 · 0.46 · 0.028 | 0/10 · 1.00 · 0.48 · 0.028 | — |
| orchestra_fix3355 | R3 | 0/30 · 0.98 · 0.51 · 0.029 | 0/10 · 0.99 · 0.56 · 0.028 | — |
| orchestra_sender | R1 | 14/30 · 0.91 · 1.16 · 0.046 | 5/10 · 0.91 · 0.82 · 0.051 | 0/10 · 1.00 · 0.27 · 0.042 |
| orchestra_sender | R3 | 25/30 · 0.85 · 1.40 · 0.048 | 9/10 · 0.82 · 1.37 · 0.051 | 0/10 · 1.00 · 0.27 · 0.043 |
| orchestra_link | R1 | 13/30 · 0.90 · 0.71 · 0.044 | 5/10 · 0.90 · 0.53 · 0.049 | 0/10 · 1.00 · 0.21 · 0.042 |
| orchestra_link | R3 | 26/30 · 0.84 · 0.69 · 0.047 | 4/10 · 0.91 · 0.49 · 0.049 | 0/10 · 1.00 · 0.21 · 0.043 |

- Stock Orchestra RB is not healthy in 58 of 60 DGRM runs; with PR #3355 it is healthy in 60 of 60 (and in 20 of 20
  UDGM runs). The radio, the seeds and every other setting are the same, so in the twin the difference is the
  #3355 stall alone. `[HYPOTHESIS]` for the testbed: lossy links cause frequent parent and time-source changes, which
  is what triggers the stall (unicast to a former time source without a Tx link). Pilot 2b fits this: four senders
  stopped delivering after 18–29 min, and for m3-164 the stop follows two time-source changes.
- With the fix, Orchestra RB is the only scheduler that stays healthy on this node set. The sender- and link-based
  variants are near the 0.90 line at R1 and mostly below it at R3; their losses come from the far senders.
- Minimal is not healthy at both profiles. A sixth (R1) to a third (R3) of the runs do not form (fewer than in the first fit),
  so the twin's "not formed" should be read as "collapsed" on the testbed, where pilot 2 formed fully.

## 6. Reading the testbed against the twin

When the night logs are back:

```bash
python3 benchmark/testbed/iotlab/score_testbed.py logs --twin grenoble16_dgrm grenoble16_udgm
```

adds the twin cells next to the testbed and tree16_v3 cells in `benchmark/results/testbed/iotlab_vs_cooja.md`.

What the twin predicts for this node set, with the limits of §4:

- **Minimal:** not healthy at R1 and R3. The testbed should deliver more than the twin (pilot 2: PDR 0.30 against 0.16)
  and be "collapsed" rather than "not formed".
- **Orchestra RB (stock firmware, as flashed in nights 1 and 2):** not healthy, PDR 0.5–0.9 with low latency; pilot 2b
  (0.88) sits at the upper end of the twin's range.
- **Orchestra RB with #3355 (`orchestra_fix3355`, night 2, 3 × R1 + 3 × R3):** healthy, PDR about 0.98–0.99. A testbed
  result of 0/3 against stock RB's failures would support the stall as the cause; failures with the fix would point to
  the links or to capture instead.
- **Orchestra sender / link:** near the 0.90 line. With 5 testbed repetitions both 0/5 and 5/5 are compatible with the
  twin's rates (Jeffreys intervals in `twin_cells.md`); the healthy-mode levels (latency 0.6–1 s, duty cycle about 0.043)
  are the sharper comparison.
- **Against tree16_v3:** "every Orchestra variant 0/10" is a tree16_v3 result. On these 16 nodes the twin reproduces it
  only for RB with the #3355 fix, so a testbed "not healthy" for Orchestra is not by itself a contradiction of the
  Cooja reference; compare it with the twin cell.

## 7. Limits

- Two pilot runs (one evening, Minimal and Orchestra RB at R1) are the whole calibration, and the validation in §4 uses
  the same runs. Link quality in a building changes with time of day and with other users' traffic; the night runs may
  see other links.
- The twin is harsher than the testbed (§4), most likely because Cooja has no capture effect. Where it says "not
  healthy" because of collisions, the testbed may still be healthy; where the cause is a weak link or the #3355
  stall, the twin should hold.
- Foreign traffic on the channels (another PAN in the pilot logs) and clock drift are not modelled.
- Cooja sometimes loads DGRM edges before the motes exist (a race in `Simulation.addMote`), and sometimes stops with a
  known NullPointerException after a finished run. The Cooja adapter repeats both; a repeated run gives the same result
  for the same seed.

## 8. Reproduce

```bash
python3 benchmark/testbed/iotlab/to_cooja_log.py <pilot2 rep_0> /tmp/tb_p2
python3 benchmark/testbed/iotlab/to_cooja_log.py <pilot2b rep_0> /tmp/tb_p2b
python3 benchmark/testbed/twin/calibrate_dgrm.py /tmp/tb_p2:minimal:R1_light /tmp/tb_p2b:orchestra:R1_light \
    --unicast --iters 3 --seeds 10 -P 4                                                     # -> links_dgrm.json
python3 benchmark/testbed/twin/calibrate_dgrm.py /tmp/tb_p2 --udgm 2,3,5,8,12 --seeds 8 --out benchmark/testbed/twin/udgm_fit.json
python3 benchmark/testbed/twin/gen_twin.py dgrm && python3 benchmark/testbed/twin/gen_twin.py udgm --tx 5 --intf 10 --rx 0.3
python3 benchmark/harness/run_benchmark.py --scenario grenoble16_dgrm --submissions minimal orchestra orchestra_fix3355 \
    orchestra_sender orchestra_link --profiles R1_light R3_heavy --seeds 30 --max-cooja 4
python3 benchmark/testbed/twin/summarize_twin.py grenoble16_dgrm grenoble16_udgm > benchmark/results/testbed_twin/twin_cells.md
python3 benchmark/testbed/twin/validate_twin.py /tmp/tb_p2b <twin run dirs>                  # §4
```

Contiki-NG 0c5e78b9f, Cooja fabff3e, JDK 25 (Ubuntu openjdk-25-jdk-headless). One twin run takes 25–60 s.

## 8. Node m3-143 in place of m3-142, and the testbed address hash `[PROPOSED]`

**Node swap.** m3-142 is reserved by another user until 2026-12-30, so the campaign from 2026-12-29 on uses m3-143
(`TESTBED_PLAN_IOTLAB.md`). `grenoble16_nodes_143.json` has m3-143 at cooja id 4. Its links are not fitted (no
pilot ran with it):
- `links_dgrm_143_distance.json` (scenario `grenoble16_143_dgrm`): each pair with m3-143 gets the median fitted ratio of
  the pairs (without m3-142) within 0.5 m of the same distance. Checked on m3-142, this model is off by 0.12 on
  average (largest 0.41) against m3-142's fitted ratios, so the pairs of m3-143 are a rough estimate.
- `links_dgrm_143_proxy142.json` (scenario `grenoble16_143proxy_dgrm`): m3-143 takes m3-142's fitted ratios, a
  sensitivity check.
With either, m3-143 is 1 hop from the root at ratio ≥ 0.5 (2 at ≥ 0.8), as m3-142. A refit on the first runs with
m3-143 (`calibrate_dgrm.py`, pairs with node 4 only) would replace the estimate.

**Address hash.** In Cooja the Orchestra hash (last byte of the link-layer address) is the node id, 1..16, so every
node has its own RB cell. On the testbed it is the last byte of the board uid, and several boards share one: the 16
nodes of pilot 2b use 9 distinct RB cells, the root's cell is shared with m3-142 and m3-149, and m3-138, 144 and 152
share another (`benchmark/case_studies/twin_hash/testbed_hash.json`). Since node numbering alone moves Orchestra
latency by up to 2× in Cooja (branch `numbering-distribution`), `make_tbhash_variants.py` writes Orchestra RB, SB and
link-based variants whose hash is the testbed byte of each node (`*_twin_tbhash` for the pilot set, `*_twin143_tbhash`
for the set with m3-143).

First result (`[VERIFIED]`, `grenoble16_dgrm`, R1_light, seeds 6001–6010): stock Orchestra RB collapses in all 10 runs
with either hash (latency 0.49 s with both, PDR against the offered load 0.63 vs 0.65), so the rpl_ns bug (§6) and
not the cell layout decides that cell.

Full first result (`[VERIFIED]`, `grenoble16_dgrm`, seeds 6001–6010, published hash → testbed hash, healthy runs of 10
and median latency over all runs):

| Scheduler | R1_light healthy, latency | R3_heavy healthy, latency |
|---|---|---|
| Orchestra RB | 0 → 0, 0.49 → 0.49 s | 0 → 0, 0.52 → 0.55 s |
| Orchestra SB | 6 → 4, 0.87 → 0.99 s | 1 → 4, 1.35 → 1.30 s |
| Orchestra link-based | 6 → 8, 0.71 → 0.67 s | 2 → 2, 0.63 → 0.71 s |

No difference is significant (Fisher p ≥ 0.30, Mann–Whitney p ≥ 0.12 for latency). In this twin the shared cells of
the testbed hash do not change the outcome measurably: the lossy DGRM links and (for RB) the rpl_ns bug dominate.
This differs from the regular tree16 topology, where renumbering alone moves Orchestra latency up to 2×. At this
sample size the twin–testbed comparison is therefore not visibly confounded by the hash, but 10 seeds cannot exclude
an effect of the size of the differences above.

### m3-143 in place of m3-142: stock submissions (`[VERIFIED]`, 2026-12-29)

`grenoble16_143_dgrm` (links of 143 from the distance model) against `grenoble16_dgrm`, Cooja, seeds 6001–6010,
healthy runs of 10 and median latency over all runs:

| Submission | R1_light | R3_heavy |
|---|---|---|
| Minimal | 0 → 0 | 0 → 0 |
| Orchestra RB (stock) | 0 → 0, 0.49 → 0.49 s | 0 → 0, 0.52 → 0.52 s |
| Orchestra RB + PR #3355 | 10 → 10, 0.46 → 0.47 s | 10 → 10, 0.54 → 0.49 s |
| Orchestra SB | 6 → 6, 0.87 → 1.11 s | 1 → 3, 1.35 → 1.29 s |
| Orchestra link-based | 6 → 3, 0.71 → 0.72 s | 2 → 4, 0.63 → 0.71 s |

No healthy count differs significantly (Fisher p ≥ 0.37); one of ten latency tests gives p = 0.04 (Minimal R3, all
runs collapsed), which is what chance gives over ten tests. The swap does not change any verdict of the twin.

With the testbed's address bytes as Orchestra hash on the same 143 twin (`[VERIFIED]`, same seeds; published hash →
testbed hash): RB R1 0 → 1 healthy (0.49 → 0.40 s), R3 0 → 0; SB R1 6 → 4, R3 3 → 4; link-based R1 3 → 8 (Fisher
p = 0.07), R3 4 → 3. No difference is significant at 0.05. As with 142, the hash does not visibly change the twin's
verdicts at 10 seeds. The twin to compare with the testbed runs of day 1 (nodes with 143) is
`grenoble16_143_dgrm` with the testbed hash (`benchmark/case_studies/twin_hash/*_twin143_tbhash`).
