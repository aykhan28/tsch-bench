# Reproducing tsch-bench with one command

Everything in the benchmark is a deterministic function of the pinned simulator commits ([`VERSIONS.md`](VERSIONS.md)),
the scenario files and the seeds. A rerun therefore has to give **the same run records, KPI for KPI**, not just similar
numbers. `scripts/reproduce.sh` reruns a chosen part of the benchmark and checks exactly that.

## With Docker (recommended)

```bash
git clone https://github.com/aykhan28/tsch-bench.git && cd tsch-bench
docker build -t tsch-bench -f docker/Dockerfile .                # ~10 min: Ubuntu 24.04, OpenJDK 25, the three simulators
docker run --rm -v "$PWD/out:/out" tsch-bench smoke               # 15 runs, a few minutes
docker run --rm -v "$PWD/out:/out" tsch-bench tree16              # 450 runs
docker run --rm -v "$PWD/out:/out" tsch-bench all                 # every published run + analyses + leaderboard
```

`-e JOBS=8 -e COOJA_JOBS=4` sets the number of parallel runs (default: number of CPUs, and half of it for Cooja).

## Without Docker

Install the tools listed in the README (Java 25, a C toolchain, Python 3, Node.js), then

```bash
scripts/setup_sims.sh            # clones the simulators at the pinned commits, applies the TSCH-Sim heap fix, builds Cooja
scripts/reproduce.sh smoke       # results in ./repro_out (set OUT=... to change)
git checkout -- benchmark/results benchmark/case_studies/results benchmark/leaderboard docs   # restore the published files
```

The native run writes into the checkout like the normal harness does, so restore the published files afterwards.
Raw simulator outputs go to `$OUT/raw` (or stay in `benchmark/results/runs/` if that folder already exists; it is never
deleted).

## Tiers

| Tier | What runs | Runs | Wall clock measured here (4 vCPU, shared with other jobs) |
|---|---|---|---|
| `smoke` | tree16_v3, all five schedulers, R1_light, first seed, Cooja + 6TiSCH + TSCH-Sim | 15 | 3–5 min |
| `tree16` | tree16_v3, 5 schedulers × 3 profiles × 10 seeds × 3 simulators | 450 | 1 h 48 min |
| `generalization` | 3 topologies × 3 schedulers × 2 profiles × 5 seeds × 3 simulators | 270 | not measured |
| `msf` | MSF and MSF with L = 101 on tree16_v3, 6TiSCH Simulator only | 60 | 6 min |
| `analysis` | case studies, generalization analysis, leaderboard (needs the raw runs of the tiers above) | — | not measured |
| `all` | `tree16` + `generalization` + `msf` + `analysis` | 780 | not measured |

## Output

```
out/
  published/       copy of the committed results, taken before anything is rerun
  regenerated/     the runs.jsonl / scores.json files this tier rewrote
  raw/             raw simulator outputs (Cooja logs, 6TiSCH simData, TSCH-Sim logs)
  comparison.md    scripts/compare_runs.py: identical / different / failed records
  comparison.json
  reproduce.log
  products/        (analysis tier) case-study tables, generalization tables, leaderboard
```

`comparison.md` counts every regenerated run record that is identical to the published one in all KPIs (exact float
equality; wall-clock time is ignored). The script exits with code 1 if any record differs or a run failed.

## What was checked (2026-12-28/29)

| Check | Result |
|---|---|
| `smoke`, native (Ubuntu 24.04, OpenJDK 25.0.5, Python 3.12, numpy 2.5.3) | 15 / 15 records identical |
| `smoke`, Docker image built from `docker/Dockerfile` | 15 / 15 records identical |
| `smoke`, native, TSCH-Sim at upstream `2fe2cea` without local patch (branch `integration-all`, 2026-12-29) | 15 / 15 records identical |
| `smoke`, Docker image rebuilt from `docker/Dockerfile` on `integration-all` (TSCH-Sim `2fe2cea`, 2026-12-30) | 15 / 15 records identical |
| `tree16`, Docker | 450 / 450 records and 5 / 5 `scores.json` identical |
| `msf`, Docker | 60 / 60 identical on every KPI of the (pre-v1.5) published records |

Details: [`REPRODUCE_CHECK.md`](REPRODUCE_CHECK.md).

## Not covered

- The PoC experiments under `experiments/pilot_*` and their figures 1–7 (`scripts/analyze_poc*.py`). The benchmark
  only reads their committed analysis files (`experiments/pilot_v3_3sim/analysis/`).
- The analysis products are regenerated, but only run records and `scores.json` are compared automatically. Tables and
  the leaderboard page contain dates; compare them with `git diff` after a native run.
- Results depend on the pinned simulator commits. Newer Contiki-NG, Cooja or 6TiSCH Simulator versions will give other
  numbers; that is expected and is not a reproduction failure.
