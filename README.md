# tsch-bench

**Open multi-simulator benchmark and cross-simulator calibration framework for IEEE 802.15.4e TSCH networks.**

A TSCH scheduler decides when each device in a low-power wireless network may transmit. tsch-bench runs the same scheduler, on the same scenario, in three simulators:

- **Cooja / Contiki-NG**: the high-fidelity reference. It runs real firmware, and only its results decide the ranking.
- **6TiSCH Simulator** and **TSCH-Sim**: faster, more abstract simulators. The benchmark measures how far their results can be trusted for each scheduler.

### Live leaderboard: <https://aykhan28.github.io/tsch-bench/>

The page offers four views:

- **Leaderboard**: ranking per scenario and traffic profile. Every technical term has an ⓘ button with a plain-English explanation.
- **Case studies**: MSF (RFC 9033) and an ALICE-inspired Orchestra variant checked against the calibration models.
- **Paper Metric Translator**: enter results from your own 6TiSCH Simulator study and get the expected Cooja behaviour with prediction intervals. Everything is computed in the browser.
- **Generalization**: rankings and calibration on three additional network topologies.

## What is measured

Runs of these networks are bimodal: they either work or collapse. Each scheduler is therefore scored with three components instead of a single average:

1. **P_collapse**: the share of runs that do not end healthy. Since v1.5 a run is *not formed* when fewer than 80 % of the sending nodes were synchronised with an RPL parent before the end of the warm-up; otherwise it *collapses* when fewer than 90 % of the packets the nodes should have sent arrive (PDR against the offered load), or the mean latency is above 10 s.
2. **Healthy mode**: delivery ratio, latency, radio duty cycle and control overhead in the runs that work.
3. **Collapse mode**: the same metrics in the other runs.

Until v1.4 the rule was PDR_net < 0.95 or latency > 10 s. PDR_net counts only packets that nodes actually sent, so a network in which many nodes stayed silent could still look healthy. [`docs/METRIC_REVISION_V1_5.md`](docs/METRIC_REVISION_V1_5.md) explains the change, shows which results moved and how much the outcome depends on the 0.90 threshold. The translator model, the case studies and the zero-shot generalization check were refitted on the new rule in v1.6: [`docs/METRIC_REVISION_V1_6.md`](docs/METRIC_REVISION_V1_6.md).

The leaderboard also shows a **static collision-free schedule** as a control reference. It is computed offline from the known node positions and never changes during a run; it shows what the same network does when no data packet competes for a shared cell. It is not a scheduler proposal and is not ranked.

Two scores describe how well the faster simulators track Cooja:

- **CSCS** (cross-simulator consistency score): agreement on the three components.
- **CSPA** (cross-simulator prediction accuracy): how often calibrated predictions from the 6TiSCH Simulator contain the Cooja result.

## Upstream contribution

The benchmark surfaced a bug in Contiki-NG's Orchestra `rpl_ns` rule.

- **Symptom**: after a time-source change, unicast frames to a former time source are never sent, and they block the node's whole TSCH queue.
- **Report**: [contiki-ng/contiki-ng#3354](https://github.com/contiki-ng/contiki-ng/issues/3354). **Fix**: [contiki-ng/contiki-ng#3355](https://github.com/contiki-ng/contiki-ng/pull/3355), with a Cooja regression test (`tests/07-simulation-base/32-rpl-tsch-orchestra-unicast-to-former-time-source-ns.csc`). The bug came in with PR #1520.
- **Materials** in [`docs/upstream_bug_report/`](docs/upstream_bug_report/):
  - a 3-node Cooja reproducer;
  - the patch;
  - a validation report. With the patch, collapse on the 24-node dense topology dropped from 5/5 to 0/5 runs. It is the only cell of the benchmark that the patch changes.

The benchmark also found a timer-queue bug in TSCH-Sim that delays periodic packets and lowers the offered load: [edi-riga/tsch-sim#37](https://github.com/edi-riga/tsch-sim/issues/37). The maintainer confirmed it and fixed it upstream in [PR #38](https://github.com/edi-riga/tsch-sim/pull/38) (merge commit `52a55b2`), which also fixes the second reported problem (stale heap positions of removed timers). That commit gives the same results as our earlier patch on all 320 TSCH-Sim runs ([`docs/TSCHSIM_UPSTREAM_FIX.md`](docs/TSCHSIM_UPSTREAM_FIX.md)). The benchmark pins TSCH-Sim to the later merge `2fe2cea`, which adds PR #39: a packet dropped before it was transmitted no longer counts against the link, as in Contiki-NG and the 6TiSCH Simulator. This changes 28 of the 240 published TSCH-Sim runs, all but a few in Minimal, and no ranking. TSCH-Sim's Minimal now collapses less often than in Cooja and the 6TiSCH Simulator; the cause of that gap is not known ([`docs/TSCHSIM_PR39.md`](docs/TSCHSIM_PR39.md)).

## Repository layout

```
benchmark/      harness, simulator adapters, scorer, scenarios, scheduler submissions, results, leaderboard
  harness/run_benchmark.py         scenario × schedulers × profiles × seeds × simulators → runs.jsonl → scores.json
  leaderboard/build_leaderboard.py builds the leaderboard page (also docs/index.html for GitHub Pages)
  CONTRIBUTING_SCHEDULER.md        step-by-step guide for adding a scheduler
experiments/    materialized scenarios: topologies, firmware, Cooja .csc files, simulator configs
scripts/        scenario generators, analysis and single-run helpers
docs/           write-ups for each version, figures, GitHub Pages site, upstream bug report
```

## Setup

The three simulators are not vendored. Clone them into `repos/` at the commits pinned in [`docs/VERSIONS.md`](docs/VERSIONS.md):

```bash
git clone https://github.com/aykhan28/tsch-bench.git && cd tsch-bench
mkdir -p repos
git clone https://github.com/contiki-ng/contiki-ng.git repos/contiki-ng
git -C repos/contiki-ng checkout 0c5e78b9f08f6a022acb09847865619155271bb8
git -C repos/contiki-ng submodule update --init --recursive
(cd repos/contiki-ng/tools/cooja && ./gradlew jar)              # Cooja (fetches its own JDK)
git clone https://bitbucket.org/6tisch/simulator.git repos/6tisch-simulator
git -C repos/6tisch-simulator checkout 5b6e9f289a86624b91a46897c800309595ee81c3
git clone https://github.com/edi-riga/tsch-sim.git repos/tsch-sim
git -C repos/tsch-sim checkout 2fe2cea   # heap fix (#37, PR #38) and PR #39 (no ETX penalty for local drops), docs/TSCHSIM_PR39.md

# Python dependencies of the 6TiSCH Simulator, kept local (the adapters add .pydeps to PYTHONPATH)
python3 -m pip install --target .pydeps future netaddr k7 gitpython psutil
python3 -m pip install numpy scipy jsonschema   # or your distribution's packages
```

You also need:

- Node.js ≥ 8 for TSCH-Sim;
- a C toolchain for Cooja's native motes;
- Java, to start Cooja.

The versions used are listed in `docs/VERSIONS.md`.

## Quick start

```bash
# run the benchmark (raw outputs go to benchmark/results/runs/, which is git-ignored)
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 \
    --submissions minimal orchestra orchestra_sender orchestra_link dedicated_static \
    --profiles R1_light R2_mod R3_heavy --seeds 10 -P 8 --max-cooja 4

# rebuild the leaderboard (add --pages to refresh docs/index.html for GitHub Pages)
python3 benchmark/leaderboard/build_leaderboard.py --pages
```

## Adding a scheduler

A scheduler is a folder under `benchmark/submissions/<id>/` with a `submission.json`. The file describes the scheduler and, for each simulator, an adapter:

- `native`: the simulator's own implementation;
- `port`: your re-implementation, with its deviations declared;
- `unavailable`.

The adapters may only change scheduler settings. Topology, radio, traffic and MAC parameters are protected, so every submission runs the same scenario.

1. Copy the template from [`benchmark/CONTRIBUTING_SCHEDULER.md`](benchmark/CONTRIBUTING_SCHEDULER.md) and fill in the adapters. Each simulator takes a different form:
   - 6TiSCH Simulator: a Python scheduling-function plugin.
   - TSCH-Sim: a JavaScript plugin.
   - Cooja: Contiki-NG modules, sources and `#define`s.
2. Run a one-seed smoke test, then check that your cells really carry the traffic (`benchmark/harness/verify_cells.py`).
3. Run the full matrix (10 seeds × 3 profiles × 3 simulators), score it, rebuild the leaderboard and open a pull request.

## License

The project is released under the [MIT License](LICENSE). Two exceptions keep their own licenses:

- Files copied from Contiki-NG (`docs/upstream_bug_report/reproducer/udp-*.c`) stay under Contiki-NG's BSD 3-clause license.
- The external simulators cloned into `repos/` are under their respective licenses.
