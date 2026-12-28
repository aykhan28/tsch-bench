# Seed-count check: tree16_v3 with 30 seeds (v1.6 results)

Date: 2026-12-28. Branch `seeds-30-critical`, based on `refit-v2-rule` (v1.6, [`METRIC_REVISION_V1_6.md`](METRIC_REVISION_V1_6.md)).
Labels as in v1.5/v1.6: `[VERIFIED]` recomputed here, `[INFERRED]` taken from other evidence, `[HYPOTHESIS]` not tested.

Question: the v1.6 M2 result for Orchestra RB (CSPA 0.99 → 0.50) and the v2 verdicts of Minimal (Cooja R1 4/10 not
healthy, R3 0/10 healthy) rest on 10 seeds per cell. Do they hold with 30?

## 1. Which cells rest on few seeds

- Every tree16_v3 cell of the M2 calibration and of Table CS-3 has 10 seeds per simulator (5 schedulers × R1–R3).
- The M2 healthy mode of Minimal rests on very few Cooja runs: 6 at R1, 1 at R2 and 0 at R3 (so Minimal R3 is left out
  of the calibration), and on 5 / 1 / 2 healthy 6TiSCH runs.
- The four Orchestra variants and the static reference have no unhealthy run in either simulator.
- Not covered here: the three generalization topologies (5 seeds per cell, zero-shot part of Tables G-5/G-6) and the
  V4 training set (pilot_v3 Minimal R1–R4, 10 seeds; R4_stress is not a benchmark profile).

## 2. Runs `[VERIFIED]`

- tree16_v3, all five schedulers, R1_light / R2_mod / R3_heavy, seeds 3001–3030, Cooja and 6TiSCH: 900 runs with the
  unmodified pinned simulators (Contiki-NG 0c5e78b9, Cooja fabff3ee built with OpenJDK 25.0.5 from Ubuntu, 6TiSCH
  Simulator 5b6e9f28). All 900 runs finished and have KPIs.
- The 300 runs with the published seeds 3001–3010 are identical to the published `runs.jsonl` records in every KPI.
- The run records are in [`benchmark/results_seeds30/tree16_v3/`](../benchmark/results_seeds30/tree16_v3/).
  Raw logs are not committed.
- Two new Cooja Minimal runs delivered no packet at all although the network formed (R1 seed 3024, formed 0.80;
  R2 seed 3022, formed 1.00). They are collapsed under v2 (no latency). `analyze_case_studies.py` used to crash on the
  missing latency when computing the observed Cooja median; that median now skips such runs.

## 3. Healthy / not healthy verdicts (Table S-1) `[VERIFIED]`

Not healthy under the v2 rule, Jeffreys 95% interval:

| Cell | 10 seeds | 30 seeds |
|---|---|---|
| Cooja Minimal R1 | 4/10 [0.15, 0.70] | 13/30 [0.27, 0.61] |
| Cooja Minimal R2 | 9/10 [0.62, 0.99] | 27/30 [0.76, 0.97] |
| Cooja Minimal R3 | 10/10 [0.78, 1.00] | 30/30 [0.92, 1.00] |
| 6TiSCH Minimal R1 | 5/10 [0.22, 0.78] | 14/30 [0.30, 0.64] |
| 6TiSCH Minimal R2 | 9/10 [0.62, 0.99] | 25/30 [0.67, 0.93] |
| 6TiSCH Minimal R3 | 8/10 [0.50, 0.96] | 24/30 [0.63, 0.91] |
| Orchestra RB / SB / link-based, static reference (both simulators, all profiles) | 0/10 [0, 0.22] | 0/30 [0, 0.08] |

- The 10-seed shares are confirmed; the intervals are about half as wide. Cooja Minimal R1 is close to a coin flip
  (0.43), R3 still has no healthy Cooja run, so Minimal R3 stays out of the M2 calibration.
- Most Cooja Minimal verdicts come from PDR against the offered load, often together with latency > 10 s; one run per
  profile is not formed. The full breakdown is in [`seeds30_tables.md`](../benchmark/case_studies/results_seeds30/seeds30_tables.md).

## 4. M2 with more seeds (Tables S-2 to S-4) `[VERIFIED]`

Leave-one-scheduler-out CSPA, same method as v1.6 (`analyze_case_studies.py --skip-msf`):

| Seed set (6TiSCH / Cooja) | Minimal | Orchestra RB | Orchestra SB | Link-based | Static reference |
|---|---|---|---|---|---|
| published 3001–3010 / 3001–3010 | 0.97 | **0.50** | 1.00 | 0.99 | 0.75 |
| 3001–3030 / 3001–3030 | 0.89 | **0.50** | 1.00 | 1.00 | 0.75 |
| 3011–3020 / 3011–3020 | 0.87 | **0.50** | 1.00 | 1.00 | 0.75 |
| 3021–3030 / 3021–3030 | 0.87 | **0.50** | 1.00 | 1.00 | 0.75 |
| 3001–3010 / 3001–3030 | 0.93 | 0.50 | 1.00 | 1.00 | 0.75 |
| 3001–3030 / 3001–3010 | 0.92 | 0.50 | 1.00 | 1.00 | 0.75 |

- With the published seeds, the rerun reproduces every published per-metric M2 coverage exactly.
- **Orchestra RB 0.50 is not a small-sample effect.** It is the same with 30 seeds and in each disjoint 10-seed block.
  With 30 seeds, its latency and DC coverage are 0.00 [0.00, 0.03] over 90 Cooja runs; PDR and control 1.00.
  Cause: in Cooja, Orchestra RB has a latency of 0.32–0.35 s against 0.20–0.24 s in 6TiSCH, while SB and link-based
  have about the same latency in both. Its Cooja DC (2.8%) is also lower than what the calibration learns from SB and
  link-based (4.2%). The calibration residuals come only from the spread within cells, so the 95% intervals are very
  narrow (e.g. R1 latency 0.18–0.20 s) and miss a scheduler-level offset completely.
- The static reference stays at 0.75 (DC coverage 0.00) for the same reason.
- Minimal gets worse: 0.97 with the published seeds, 0.87–0.89 with other or more seeds (DC coverage 0.70
  [0.60, 0.79] with 30 seeds). The published 0.97 was on the optimistic side.
- The DC slope stays negative with every seed set (b ≈ −0.9 to −1.1, CI below 0), so the v1.6 finding that duty cycle
  does not translate holds. The PDR and latency slopes do not move.

## 5. What this means

- The v1.6 numbers that rest on few seeds hold: no verdict changes direction, and the M2 coverages of the Orchestra
  variants and the static reference are the same with 30 seeds.
- `[HYPOTHESIS]` The weak point of M2 is its predictive interval, not the seed count: a residual pool that leaves out
  between-scheduler variation is too narrow. A scheduler-level variance term (for example from the leave-one-out
  residuals of the cell medians) would be the next thing to test. Not done here.
- The v1.6 sensitivity variant (fallback: Minimal R3 kept in the calibration, RB 1.00) is a method choice, not a
  seed effect: with 30 seeds Minimal R3 still has no healthy Cooja run.

## 6. Not done

- The generalization topologies (5 seeds per cell) and the V4 training set (10 seeds) were not extended.
- M1 is unchanged: it is trained on the 10-seed pilot data, so its P̂_collapse in the 30-seed tables comes from the
  same model (Minimal R1 0.65 against 13/30 observed).
- TSCH-Sim was not rerun (M2 uses 6TiSCH only).
- The published `results/`, `case_studies/results/`, leaderboard and site are unchanged.

## 7. Reproduce

```bash
# in a scratch checkout with repos/ and .pydeps as in the README
python3 - <<'EOF'
import json; p = 'benchmark/scenarios/tree16_v3.json'; d = json.load(open(p))
d['seeds']['list'] = list(range(3001, 3031)); json.dump(d, open(p, 'w'), indent=1)
EOF
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 --submissions minimal orchestra orchestra_sender \
    orchestra_link dedicated_static --profiles R1_light R2_mod R3_heavy --seeds 30 --sims cooja 6tisch -P 2 --max-cooja 4
# then, from this branch (the summary re-parses the raw 6TiSCH logs of the scratch checkout)
python3 benchmark/case_studies/seeds30_summary.py --results-dir <scratch>/benchmark/results \
    --out benchmark/case_studies/results_seeds30
```

Wall clock here (4 vCPU): about 2 h for the 900 runs, about 25 min for the six M2 refits.
