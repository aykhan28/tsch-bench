# TSCH Benchmark & Leaderboard (core, v0.1)

This benchmark runs a TSCH scheduling algorithm in three simulators (6TiSCH Simulator, TSCH-Sim and Cooja/Contiki-NG) on the same scenario. Each scheduler is scored with the three-component evaluation established in PoC v4.
**Cooja/Contiki-NG is the high-fidelity reference simulator**: ranks are computed from Cooja results only. The other two simulators are scored on how well they agree with Cooja for that scheduler (CSCS).

Tags: `[VERIFIED]` = checked against code or run outputs in this repo; `[PROPOSED]` = design choice of this platform, not yet validated externally.

## Layout

```
benchmark/
  schemas/scenario.schema.json      scenario: topology, radio, traffic profiles, TSCH/MAC, window, collapse rule, seeds  [PROPOSED]
  schemas/submission.schema.json    scheduler metadata + per-simulator adapter overlay (fidelity: native|port|unavailable) [PROPOSED]
  scenarios/tree16_v3.json          PoC v3/v4 16-node stressed scenario (materialized in experiments/pilot_v3_3sim)
  submissions/<id>/submission.json  one folder per scheduler (+ optional plugin code)
  adapters/                         6tisch.py · tschsim.py · cooja.py · sixtisch_launcher.py (plugin SF loader)
  harness/run_benchmark.py          matrix runner -> results/<scenario>/<submission>/{runs.jsonl,scores.json}
  harness/kpi.py                    KPIs via the PoC v3 parsers (scripts/analyze_poc_v3.py)
  metrics/tri_modal_scorer.py       P_collapse · healthy mode · collapse mode · CSCS
  leaderboard/build_leaderboard.py  -> leaderboard/{LEADERBOARD.md, index.html, leaderboard.json}
  results/                          scores (tracked) and raw runs (results/runs/, git-ignored)
```

## Quick start

```bash
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 --submissions minimal orchestra \
    --profiles R1_light R3_heavy --seeds 3 -P 6      # 36 runs, ~3 min on 8 cores
python3 benchmark/leaderboard/build_leaderboard.py    # open benchmark/leaderboard/index.html
```

Completed runs (`run_meta.json` with exit code 0) are reused. Use `--score-only` to re-score without running again.

## Adding a scheduler

1. Create `benchmark/submissions/<id>/submission.json`; it is validated against `schemas/submission.schema.json`.
2. Declare one adapter per simulator. Adapters may set **only scheduler settings**; overlays on protected scenario keys (topology, radio, traffic, MAC retries/backoff/queue, timing, seed) are rejected.
   - **6TiSCH Simulator:** `sf_class`, optional `plugin: "path.py:SchedulingFunction<Name>"` (registered in `SimEngine.Mote.sf` at launch, so no fork is needed), `settings` overlay.
   - **TSCH-Sim:** `scheduling_algorithm` (a scheduler's `plugin_name`), `config` overlay.
   - **Cooja:** `modules`, `sources` (extra `.c` files), `defines` (project-conf.h; replaced or appended), `cflags`.
3. Mark each adapter `native`, `port` or `unavailable`. For a `port`, list known behavioural `deviations`; they are shown on the leaderboard. An `unavailable` simulator gives N/A cells and a partial CSCS.
4. Run the harness with `--submissions <id>`, then rebuild the leaderboard.

## Scoring

| Component | Definition | Tag |
|---|---|---|
| 1. P_collapse | share of runs with PDR_net < 0.95 or mean latency > 10 s (scenario `collapse_rule`); Jeffreys 95 % interval | `[VERIFIED]` definition (docs/POC_V4_RESULTS.md §1) |
| 2. Healthy mode | median, quartiles and range of PDR_net, PDR, latency, duty cycle and control rate over non-collapsed runs | `[VERIFIED]` |
| 3. Collapse mode | the same over collapsed runs | `[VERIFIED]` |
| CSCS | (1−\|p_s−p_ref\|)·[(1−p_ref)·A_healthy + p_ref·A_collapse], A = mean_m exp(−W1) on logit/log scales; 90 % seed bootstrap | `[PROPOSED]` |
| Rank | per profile on Cooja: lower P_collapse → higher healthy PDR_net → lower healthy latency | `[PROPOSED]` |

## Verification of the core

- `[VERIFIED]` The Minimal adapter reproduces the PoC v3 runs exactly: 18/18 runs (3 simulators × R1_light, R3_heavy × seeds 3001–3003) give the same PDR_net, PDR, latency, duty cycle and control rate as `experiments/pilot_v3_3sim/analysis/per_run.csv` (maximum absolute difference 0).
- `[VERIFIED]` Orchestra is active in all three simulators. Contiki-NG and TSCH-Sim logs show the EB/unicast/common rules with sizes 397/17/31. The 6TiSCH port installs slotframe-1 cells and sends no 6P messages.
- `[PROPOSED]` CSCS and the ranking rule have not yet been checked against an external criterion. With n = 3 per cell, every result is preliminary.
