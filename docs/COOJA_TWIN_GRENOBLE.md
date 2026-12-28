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
R3_heavy, 30 min runs with the 600–1770 s window, KPI parser, collapse rule v2, the four schedulers of the night
campaign (`minimal`, `orchestra`, `orchestra_sender`, `orchestra_link`) with their unchanged submissions.

Different: node coordinates and the radio medium.

- **Nodes** (`grenoble16_nodes.json`): root m3-135, senders m3-138…171, in the Cooja id order of `to_cooja_log.py`
  (root → 1, senders → 2..16 by M3 number). Coordinates from a public snapshot of the IoT-LAB node list
  (openwsn-berkeley/mercator, `metas/locations.json`, 2019). The live node list was not reachable from this session
  (no route to the IoT-LAB API). The corridor length root → m3-171, 10.8 m, equals what `pick_nodes.py` printed from
  the live list. m3-138 is missing in the snapshot; it is placed at (1.00, 13.83) from the regular F2 grid
  (odd numbers x = 0.40, even x = 1.00, one pair every 0.60 m). **To check against `iotlab-status`.**
- **Radio, main twin `grenoble16_dgrm`**: Cooja DirectedGraphMedium, one edge per ordered node pair with its own
  reception ratio (asymmetric), fitted to testbed pilot 2 (§3).
- **Radio, sensitivity twin `grenoble16_udgm`**: Cooja UDGM disk, 5 m range (reception ratio 1 at 0 m falling to 0.3 at
  5 m), interference 10 m. Range chosen by a grid (§3).

## 3. Calibration

Data: pilot 2 (experiment 467263, Minimal, R1_light, one 30 min run), converted with `to_cooja_log.py`.

`[VERIFIED]` What the pilot shows about the links (`link_stats.py`):
- Frames were decoded up to 7.8 m away, and the reception share falls only slowly with distance (0.5 at < 1 m, about
  0.3 at 2–5 m, 0.2–0.4 at 5–8 m). A disk model does not describe this.
- Links are strongly asymmetric. m3-145 is heard well by many nodes (0.70 at 3 m by the root), but the root's frames
  reach m3-145 in 0.06 of the cases. Unicast from the far senders to m3-145 succeeds in 4–13 % of the attempts.
- All 16 nodes were associated 84–100 % of the time, yet the six furthest senders delivered nothing.

Fit target (`calibrate_dgrm.py`): for each ordered pair (s, d), the share of the frames s sent in broadcast cells (EB,
DIO, DIS) that d logged as received, counted only while d was associated. This is not the bare link PRR: it also
contains collisions in the shared cell and half-duplex. So the twin is run with the same scheduler and load as the pilot
(Minimal, R1, 12 seeds 9001–9012), the same share is measured in its logs, and each edge ratio is scaled until the two
match. Every one of the 240 ordered pairs had at least 20 such frames in the pilot and was fitted. Edges below a ratio
of 0.02 are left out (they neither deliver nor interfere).

`[VERIFIED]` Fit: mean absolute error of the broadcast share 0.035 (RMSE 0.07, bias −0.03) over 240 pairs. The
starting guess (1.6 × the testbed share, capped at 1) was already this close; the three fitting rounds did not improve
it further (seed noise). 35 of the 240 ratios end at 1.0. UDGM grid with the same target (8 seeds): 2/3/5/8/12 m give
MAE 0.17/0.16/0.16/0.18/0.20; 5 m was taken (lowest RMSE among the best two). The per-link model fits the target
4–5 times better than any disk. Files: `links_dgrm.json`, `udgm_fit.json`.

## 4. Validation on what was not fitted

`validate_twin.py`, twin Minimal R1 (12 seeds) against pilot 2. Files: `validation_pilot2_dgrm.json`,
`validation_pilot2_udgm.json`.

| | Pilot 2 (testbed) | DGRM twin, median [10–90 %] | UDGM twin |
|---|---|---|---|
| PDR against offered load | 0.30 | 0.14 [0.10–0.17] | 0.07 |
| latency [s] | 18.4 | 25.3 [16.4–34.2] | 36.5 |
| formed | 1.00 | 0.67 [0.60–0.73] | 0.63 |
| duty cycle | 0.023 | 0.084 [0.044–0.119] | 0.092 |
| v2 state | collapsed | 11/12 not formed, 1/12 collapsed | 8/8 not formed |
| unicast ACK success per link (60 links) | — | MAE 0.135, bias −0.134, Spearman 0.88 | MAE 0.15, Spearman 0.57 |

Per node (DGRM): the nodes next to the root deliver in both (m3-138/139: 20/19 packets on the testbed, 16/15 median in
the twin) and the senders from m3-152 on deliver nothing in both. In between the twin delivers less: m3-145 18 vs 4,
m3-149 15 vs 0. Hop counts of the delivering nodes match (1 next to the root, 2 for m3-142/144/149). The far nodes stay
associated less in the twin (m3-164: 0.24 vs 0.92 of the run).

So the twin reproduces **which** nodes reach the root and which links are good (rank correlation 0.88), but it is
**harsher than the testbed**: every unicast link succeeds about 13 percentage points less often, and the network
forms worse, delivers half as much and spends more energy.

`[HYPOTHESIS]` Cause: capture. In Cooja two frames that overlap at a receiver destroy each other; the M3's AT86RF231
usually keeps the stronger one. In Minimal's single shared cell overlaps are frequent. Supporting this: links with
ratio 1.0 in both directions still get only 0.28–0.40 ACK success in the twin against 0.56–0.70 on the testbed, and
dropping weak edges (thresholds 0.15 and 0.30 instead of 0.02) did not help (bias −0.13 both times). A capture-aware
medium is not available in Cooja; adding one would be a simulator change.

## 5. Night-campaign cells in the twin

`benchmark/results/grenoble16_dgrm/<scheduler>/runs.jsonl` (30 seeds, 6001–6030) and
`benchmark/results/grenoble16_udgm/…` (10 seeds). Table: `benchmark/results/testbed_twin/twin_cells.md`
(`summarize_twin.py`).

`[VERIFIED]` Not healthy k/n (v2 rule), and medians over all runs of PDR against the offered load · latency [s] ·
duty cycle. tree16_v3 = the benchmark's Cooja reference (10 seeds). `fix3355` = Orchestra RB with Contiki-NG PR #3355
(commit 0ed1445) applied, everything else identical (10 seeds, `benchmark/results/grenoble16_dgrm_fix3355/`).

| Scheduler | Profile | DGRM twin (30) | UDGM twin (10) | tree16_v3 (10) |
|---|---|---|---|---|
| minimal | R1 | 30/30 (28 not formed) · 0.15 · 19.7 · 0.059 | 10/10 (10 nf) · 0.07 · 32.6 · 0.109 | 4/10 · 0.99 · 2.4 · 0.010 |
| minimal | R3 | 30/30 (26 nf) · 0.13 · 25.0 · 0.069 | 10/10 (10 nf) · 0.06 · 33.9 · 0.095 | 10/10 · 0.15 · 18.4 · 0.214 |
| orchestra | R1 | 30/30 · 0.51 · 0.54 · 0.041 | 10/10 · 0.56 · 0.44 · 0.032 | 0/10 · 1.00 · 0.32 · 0.028 |
| orchestra | R3 | 30/30 · 0.49 · 0.62 · 0.048 | 10/10 · 0.52 · 0.60 · 0.046 | 0/10 · 1.00 · 0.35 · 0.028 |
| orchestra + fix3355 | R1 | 0/10 · 1.00 · 0.58 · 0.028 | — | — |
| orchestra + fix3355 | R3 | 0/10 · 1.00 · 0.67 · 0.028 | — | — |
| orchestra_sender | R1 | 19/30 · 0.85 · 1.04 · 0.051 | 5/10 · 0.91 · 0.82 · 0.051 | 0/10 · 1.00 · 0.27 · 0.042 |
| orchestra_sender | R3 | 24/30 · 0.80 · 1.70 · 0.052 | 9/10 · 0.82 · 1.37 · 0.051 | 0/10 · 1.00 · 0.27 · 0.043 |
| orchestra_link | R1 | 16/30 · 0.89 · 0.50 · 0.046 | 5/10 · 0.90 · 0.53 · 0.049 | 0/10 · 1.00 · 0.21 · 0.042 |
| orchestra_link | R3 | 18/30 · 0.87 · 0.55 · 0.047 | 4/10 · 0.91 · 0.49 · 0.049 | 0/10 · 1.00 · 0.21 · 0.043 |

Jeffreys intervals and healthy-mode medians: `benchmark/results/testbed_twin/twin_cells.md`.

- On this node set every scheduler loses packets that it does not lose on tree16_v3. The Orchestra variants stay at
  low latency (0.5–1.7 s) and miss the 0.90 threshold on PDR: some far senders get only part of their packets through.
- Stock Orchestra RB fails in all 60 twin runs (PDR about 0.5; the eight senders from m3-152 on deliver a median 27 % (R1) and
  21 % (R3) of their offered packets, against 100 % and 99 % with the fix). With PR #3355 applied it is healthy in all 20 runs (PDR 1.00). `[VERIFIED]` for the twin;
  `[HYPOTHESIS]` for the testbed: lossy links cause frequent parent switches, which is what triggers the #3355 stall
  (unicast to a former time source without a Tx link). The testbed firmware is built from 0c5e78b9f, without the fix.
- Orchestra sender- and link-based are borderline: PDR medians 0.80–0.91, half or more of the runs below 0.90.
- Minimal is not healthy at both profiles, mostly because the network does not form (in the twin; §4 says the twin
  is harsher here than the testbed).

## 6. Reading the testbed against the twin

When the night logs are back:

```bash
python3 benchmark/testbed/iotlab/score_testbed.py logs --twin grenoble16_dgrm grenoble16_udgm
```

adds the twin cells next to the testbed and tree16_v3 cells in `benchmark/results/testbed/iotlab_vs_cooja.md`.

What the twin predicts for this node set, with the limits of §4:

- **Minimal:** not healthy at R1 and R3, as in pilot 2. Expect the testbed to deliver more than the twin (pilot 2: PDR
  0.30 against the twin's 0.14) and to be "collapsed" rather than "not formed".
- **Orchestra RB:** not healthy, with low latency and PDR around 0.5, if the #3355 stall is what the twin shows. A
  testbed cell with the #3355-fixed firmware would test this directly; the twin says it should then be healthy.
- **Orchestra sender / link:** near the 0.90 line. A 0/5 or 5/5 testbed cell would both be compatible with the twin's
  rates (Jeffreys intervals in `twin_cells.md`); the healthy-mode levels (latency 0.5–1 s, duty cycle about 0.045)
  are the sharper comparison.
- **Against tree16_v3:** the claim "every Orchestra variant 0/10" is a tree16_v3 result. On these 16 nodes the twin
  does not reproduce it for sender- and link-based Orchestra (and for RB only with the #3355 fix), so a testbed "not healthy" for Orchestra is not by
  itself a contradiction of the Cooja reference; compare it with the twin cell.

## 7. Limits

- One pilot run (Minimal, R1, one evening) is the whole calibration. Link quality in a building changes with time of
  day and with other users' traffic; the night runs may see other links.
- The twin is harsher than the testbed on contention (§4). Where it says "not healthy", the testbed may still be
  healthy if the cause is collisions; where the cause is a link that is weak in both, the twin should hold.
- Foreign traffic on the channels (another PAN in the pilot logs) and clock drift are not modelled.
- m3-138's position is inferred; positions are from a 2019 snapshot.
- Cooja loads DGRM edges before the motes exist in some runs (a race in `Simulation.addMote`); the Cooja adapter
  retries such a load, which never started the simulation, so results are unaffected.

## 8. Reproduce

```bash
python3 benchmark/testbed/iotlab/to_cooja_log.py <pilot2 rep_0> /tmp/tb_p2
python3 benchmark/testbed/twin/calibrate_dgrm.py /tmp/tb_p2 --iters 3 --seeds 12 -P 4      # -> links_dgrm.json
python3 benchmark/testbed/twin/calibrate_dgrm.py /tmp/tb_p2 --udgm 2,3,5,8,12 --seeds 8 --out benchmark/testbed/twin/udgm_fit.json
python3 benchmark/testbed/twin/gen_twin.py dgrm && python3 benchmark/testbed/twin/gen_twin.py udgm --tx 5 --intf 10 --rx 0.3
python3 benchmark/harness/run_benchmark.py --scenario grenoble16_dgrm --submissions minimal orchestra orchestra_sender \
    orchestra_link --profiles R1_light R3_heavy --seeds 30 --max-cooja 4
python3 benchmark/testbed/twin/summarize_twin.py grenoble16_dgrm grenoble16_udgm > benchmark/results/testbed_twin/twin_cells.md
```

Contiki-NG 0c5e78b9f, Cooja fabff3e, JDK 25 (Ubuntu openjdk-25-jdk-headless). One twin run takes 25–60 s.
