# Foreign 802.15.4 traffic: how sensitive are the schedulers? (Cooja)

Date: 2026-12-29. Branch `foreign-traffic` (based on `main` 89c9478). Labels: `[VERIFIED]` computed here,
`[INFERRED]` from other evidence, `[HYPOTHESIS]` not tested.

**Why:** the FIT IoT-LAB Grenoble pilot runs of tree16 heard frames of another PAN (0xb56d) on the benchmark channels:
12 399 frames in 30 min in pilot 1 (up to 2.4 frames/s at one node while it listened), about 200–340 in pilots 2 and 2b
(`tsch-bench-testbed` logs, `parse_eb: frame was from ... to 0xb56d/...`). A reviewer will ask whether testbed
differences are the schedulers or the neighbours.

## 1. Setup

- One interferer mote ([`benchmark/interference/firmware/interferer.c`](../benchmark/interference/firmware/interferer.c))
  added to the unchanged tree16_v3 Cooja scenario: PAN 0xb56d, 90-byte frames (+ FCS) with Poisson arrivals, each on a
  channel drawn from the benchmark hopping sequence {15, 25, 26, 20}, no CCA, radio off between frames. It sits at the
  centroid of the nodes; UDGM interference range 100 m.
- Rates 20, 80 and 320 frames/s, i.e. 1.6%, 6.3% and 25% airtime on each channel. Rate 0 is the published benchmark run.
- All five submissions, R1_light and R3_heavy, seeds 3001–3010: 300 new Cooja runs, none failed. Scoring: v2 rule,
  unchanged KPI parser. Rates were fixed before the runs; nothing was tuned on the results.
- `[INFERRED]` The pilot-1 level (a node heard up to 2.4 foreign frames/s while listening a few % of the time) is
  plausibly in the 20–80 frames/s range on air; pilots 2/2b are far below 20. The mapping is rough: Cooja has no capture
  effect and the foreign network's channels, power and position are unknown.

## 2. Results `[VERIFIED]`

Not healthy runs (of 10) and healthy median latency; DC moves by less than 0.05 points everywhere
([`results/tables.md`](../benchmark/interference/results/tables.md), figure
[`fig9_foreign_traffic.png`](figures/fig9_foreign_traffic.png)):

| Scheduler | Profile | 0 | 20 fps | 80 fps | 320 fps |
|---|---|---|---|---|---|
| 6TiSCH Minimal | R1 | 4/10, 1.79 s | 7/10, 2.14 s | 8/10, 2.63 s | **10/10** (Fisher p = 0.011) |
| 6TiSCH Minimal | R3 | 10/10 | 10/10 | 10/10 | 10/10 (5 not formed) |
| Orchestra RB | R1 / R3 | 0, 0.32 / 0.35 s | 0, 0.33 / 0.35 s | 0, 0.36 / 0.40 s | 0 / 1, 0.41 / 0.46 s |
| Orchestra SB | R1 / R3 | 0, 0.27 / 0.27 s | 0, 0.28 / 0.29 s | 0, 0.32 / 0.32 s | 1 / 1, 0.43 / 0.42 s |
| Orchestra link-based | R1 / R3 | 0, 0.21 / 0.21 s | 0, 0.22 / 0.22 s | 0, 0.24 / 0.25 s | 2 / 1, 0.32 / 0.31 s |
| Static reference | R1 / R3 | 0, 0.15 / 0.14 s | 0, 0.15 / 0.15 s | 0, 0.16 / 0.16 s | 0, 0.18 / 0.18 s |

- **Latency is the sensitive metric.** At 80 fps healthy latency rises by 14–20% for the Orchestra variants and 7–9%
  for the static reference; at 320 fps by 30–58% and 22%. Every change from 80 fps on is significant (Mann–Whitney
  p ≤ 0.0013); at 20 fps SB and link-based already move by 4–6% (p < 0.001).
- **Delivery holds for the Orchestra variants up to 80 fps** (0/10 not healthy). At 320 fps 1–2 of 10 runs per
  variant are not healthy: two link-based and one SB R1 run did not form in time (47–73% of the senders joined by the
  end of the warm-up, delivery afterwards 0.87–0.96), and three R3 runs fell below 0.90 PDR against the offered load
  (0.80–0.86).
- **Minimal degrades first.** Its R1 collapse share goes 0.4 → 0.7 → 0.8 → 1.0; at 320 fps 2 (R1) and 5 (R3) of 10
  runs do not form. Its single shared cell collides with the foreign frames on one of the four channels each slotframe.
- **The static reference is the least affected** (no shared-cell contention; only retransmissions).
- **Ranking:** with PDR compared at 1% (`RANK_STABILITY.md` on branch `rank-stability`) the order link-based > SB > RB >
  Minimal holds at 20 and 80 fps in both profiles; at 320 fps it changes because of the 1–2 not-healthy runs above.
  With the published exact-PDR key the order of the three Orchestra variants already flips at 20 fps, by PDR
  differences below 1%.

## 3. What it means for the testbed comparison

- `[INFERRED]` At the pilot-2/2b level of foreign traffic, the Cooja results predict only small latency shifts (a few %)
  and no change in verdicts. At the pilot-1 level, expect 5–20% higher latency for the Orchestra variants and more
  collapses for Minimal R1; verdicts of the Orchestra variants should not change.
- When testbed runs are compared with Cooja, the number of foreign frames heard per run should be reported next to each
  run (it can be counted from the serial logs as above), and runs with heavy foreign traffic flagged.

## 4. Limits

- One interferer, one position, one frame size, Poisson arrivals, no CCA, no capture effect (UDGM). A real neighbour
  network may be bursty, use other channels, or back off (CCA).
- 10 seeds per cell; the 320-fps not-healthy counts (1–2 of 10) are not significant on their own.
- Not done: the same test in the Grenoble Cooja twin (branch `cooja-twin-grenoble`), where links are lossy.

## Reproduce

```bash
python3 benchmark/interference/run_interference.py --rates 20 80 320 --profiles R1_light R3_heavy --seeds 10 --max-cooja 2
python3 benchmark/interference/analyze_interference.py
```

About 2 h 30 min on 4 vCPU next to other jobs (a run takes 60–100 s instead of ~20 s because of the interferer's
events and the shared CPU).
