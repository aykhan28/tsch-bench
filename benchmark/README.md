# TSCH Benchmark & Leaderboard (v1.2 generalization suite)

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
  adapters/                         sixtisch.py · tschsim.py (plugin overlay) · cooja.py · sixtisch_launcher.py · sixtisch_sdk.py
  harness/run_benchmark.py          matrix runner -> results/<scenario>/<submission>/{runs.jsonl,scores.json}
  harness/kpi.py                    KPIs via the PoC v3 parsers (scripts/analyze_poc_v3.py) + RPL-Classic log fix
  harness/verify_cells.py           share of unicast frames sent in the rule's own cells, per simulator
  metrics/tri_modal_scorer.py       P_collapse · healthy mode · collapse mode · CSCS
  leaderboard/build_leaderboard.py  -> leaderboard/{LEADERBOARD.md, index.html, leaderboard.json}
  results/                          scores (tracked) and raw runs (results/runs/, git-ignored)
  CONTRIBUTING_SCHEDULER.md         step-by-step guide with a template for new schedulers
```

## Reference schedulers

| id | Scheduler | 6TiSCH Simulator | TSCH-Sim | Cooja/Contiki-NG |
|---|---|---|---|---|
| `minimal` | 6TiSCH Minimal (RFC 8180) | native | native | native |
| `orchestra` | Orchestra, receiver-based (rpl_ns) | port (MSF autonomous cells, 6P off) | native | native |
| `orchestra_sender` | Orchestra, sender-based (rpl_storing) | port (children from DAOs) | native | native, RPL Classic storing |
| `orchestra_link` | Orchestra link-based (ALICE-inspired) | port (children from DAOs) | native | native, RPL Classic storing |
| `dedicated_static` | Static collision-free schedule, computed offline (control reference, not ranked) | port | port (plugin) | port (Orchestra rule) |

## Quick start

```bash
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 \
    --submissions minimal orchestra orchestra_sender orchestra_link dedicated_static \
    --profiles R1_light R2_mod R3_heavy --seeds 10 -P 2 --max-cooja 6   # 450 runs
python3 benchmark/leaderboard/build_leaderboard.py    # open benchmark/leaderboard/index.html
```

Completed runs (`run_meta.json` with exit code 0) are reused. Use `--score-only` to re-score without running again.

## v1.1: case studies and the web platform

- `case_studies/run_msf.py`: native MSF (RFC 9033) in the 6TiSCH Simulator, 3 profiles × 10 seeds. Slotframe length is 29 (scenario value); `--submission msf_l101` runs the length-101 sensitivity variant. MSF has no Cooja adapter, so it is not ranked.
- `case_studies/analyze_case_studies.py`: 6TiSCH → Cooja prediction for MSF and cross-simulator prediction accuracy (CSPA) for every benchmark scheduler, including Orchestra link-based (ALICE-inspired). Two predictors are compared: M1, the V4 transfer model, and M2, the V4 collapse component plus a cross-scheduler healthy-mode calibration (leave-one-scheduler-out). Results and limits: [`../docs/CASE_STUDIES_VALIDATION.md`](../docs/CASE_STUDIES_VALIDATION.md).
- `leaderboard/index.html` has three tabs:
  - **Leaderboard**, with four ranking modes: official, latency, energy (duty cycle) and balanced Pareto. The non-official modes rank on Cooja mode-mixture expectations.
  - **Case studies.**
  - **Paper Metric Translator**: a 6TiSCH → Cooja calculator that runs in the browser.
- Publishing on GitHub Pages: [`../docs/GITHUB_PAGES.md`](../docs/GITHUB_PAGES.md) (`build_leaderboard.py --pages`).

## v1.2: topology generalization

- `scenarios/generalization/` adds three new topologies (`t_small_10n`, `t_dense_24n`, `t_deep_20n`). Each has the same radio, MAC, traffic and firmware settings as tree16_v3, and the three simulators use identical coordinates.
  - `gen_topologies.py` materializes them for all three simulators and builds their dedicated schedules.
  - `check_connectivity.py` runs the 1-seed delivery check.
  - `analyze_generalization.py` checks ranking and CSCS consistency, and tests the frozen tree16 M2 calibration zero-shot on the new topologies.
- Scenario files may live one folder below `scenarios/`; `adapters.base.scenario_path` resolves them.
- `harness/kpi.py` loads a separate parser instance for each experiment, so several scenarios can be parsed in one process.
- Running the matrix (270 runs):
  ```bash
  for sc in t_small_10n t_dense_24n t_deep_20n; do
    python3 benchmark/harness/run_benchmark.py --scenario $sc --submissions dedicated_static orchestra minimal \
        --profiles R1_light R3_heavy --seeds 5 -P 4 --max-cooja 6; done
  ```
- Results: [`../docs/GENERALIZATION_RESULTS.md`](../docs/GENERALIZATION_RESULTS.md). The leaderboard's *Scenario / topology* selector and its *Generalization* tab show the same data.

## Adding a scheduler

Full guide with a template: [`CONTRIBUTING_SCHEDULER.md`](CONTRIBUTING_SCHEDULER.md). In short:

1. Create `benchmark/submissions/<id>/submission.json`; it is validated against `schemas/submission.schema.json`.
2. Declare one adapter per simulator. Adapters may set **only scheduler settings**; overlays on protected scenario keys (topology, radio, traffic, MAC retries/backoff/queue, timing, seed) are rejected.
   - **6TiSCH Simulator:** `sf_class`, optional `plugin: "path.py:SchedulingFunction<Name>"` (registered in `SimEngine.Mote.sf` at launch, so no fork is needed), `settings` overlay.
   - **TSCH-Sim:** `scheduling_algorithm` (a scheduler's `plugin_name`), optional `plugin` (`.mjs`, run in a private overlay copy of TSCH-Sim), `config` overlay.
   - **Cooja:** `modules`, `sources` (extra `.c` files), `files`, `defines` (project-conf.h; replaced or appended), `conf_lines`, `cflags`, `routing` (declared deviation).
3. Mark each adapter `native`, `port` or `unavailable`. For a `port`, list known behavioural `deviations`; they are shown on the leaderboard. An `unavailable` simulator gives N/A cells and a partial CSCS.
4. Run the harness with `--submissions <id>`, then rebuild the leaderboard.

## Scoring

| Component | Definition | Tag |
|---|---|---|
| 1. P_collapse | share of runs that are not formed (< 80 % of senders synchronised with an RPL parent by the end of the warm-up) or collapsed (PDR against the offered load < 0.90 or mean latency > 10 s); scenario `collapse_rule`, `harness/kpi_outcome.py`; Jeffreys 95 % interval. Until v1.4: PDR_net < 0.95 or latency > 10 s (kept per run as `collapse_v1`) | `[PROPOSED]` v2 rule (docs/METRIC_REVISION_V1_5.md) |
| 2. Healthy mode | median, quartiles and range of PDR against the offered load, PDR_net, PDR, latency, duty cycle, control rate and participation over healthy runs | `[VERIFIED]` structure |
| 3. Collapse mode | the same over the other runs | `[VERIFIED]` structure |
| CSCS | (1−\|p_s−p_ref\|)·[(1−p_ref)·A_healthy + p_ref·A_collapse], A = mean_m exp(−W1) on logit/log scales; 90 % seed bootstrap | `[PROPOSED]` |
| Rank | per profile on Cooja: lower P_collapse → higher healthy PDR against the offered load → lower healthy latency; submissions with `"reference": true` are shown but not ranked | `[PROPOSED]` |

## Verification of the core

- `[VERIFIED]` The Minimal adapter reproduces the PoC v3 runs exactly: 18/18 runs (3 simulators × R1_light, R3_heavy × seeds 3001–3003) give the same PDR_net, PDR, latency, duty cycle and control rate as `experiments/pilot_v3_3sim/analysis/per_run.csv` (maximum absolute difference 0).
- `[VERIFIED]` Orchestra is active in all three simulators. Contiki-NG and TSCH-Sim logs show the EB/unicast/common rules with sizes 397/17/31. The 6TiSCH port installs slotframe-1 cells and sends no 6P messages.
- `[PROPOSED]` CSCS and the ranking rule have not yet been checked against an external criterion (no testbed runs yet).
- `[VERIFIED]` v1.0 full run: 5 schedulers × 3 profiles (R1_light, R2_mod, R3_heavy) × 10 seeds × 3 simulators = 450 runs, `n_failed = 0`. Two runs had to be repeated: a KeyError in `sixtisch_sdk.py`, fixed, and a Cooja shutdown NPE that occurred after `TEST OK`. Minimal's Cooja collapse counts under the v1 rule (2/10, 6/10, 8/10) match `docs/POC_V4_RESULTS.md` Table V4-1.
- `[VERIFIED]` In all three simulators the new schedulers' own cells carry ≥ 99.5 % of the unicast frames (`harness/verify_cells.py`, R1_light, seed 3001; see `docs/BENCHMARK_SCHEDULER_INVENTORY.md` §2).
