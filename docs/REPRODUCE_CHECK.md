# Reproduction check, 28–29 December 2026

Everything below was run with `scripts/reproduce.sh` from this branch, in the Docker image built from
`docker/Dockerfile` (Ubuntu 24.04, OpenJDK 25.0.5, Python 3.12.3, Node.js 18.19.1, gcc 13.3) unless marked native,
on a 4-vCPU cloud machine shared with other jobs. Comparison by `scripts/compare_runs.py`: every KPI of every run
record, exact float equality; wall-clock time ignored.

| Tier | Environment | Runs | Result |
|---|---|---|---|
| `smoke` | native (Ubuntu 24.04, Node 22) | 15 | 15 / 15 records identical |
| `smoke` | Docker | 15 | 15 / 15 records identical |
| `smoke` | Docker, image rebuilt from the reordered Dockerfile (6fd0f71) | 15 | 15 / 15 records identical |
| `tree16` | Docker | 450 (5 schedulers × 3 profiles × 10 seeds × 3 simulators) | **450 / 450 records identical; 5 / 5 `scores.json` identical** |
| `msf` | Docker | 60 (MSF, MSF L = 101; 6TiSCH) | 60 / 60 identical on every KPI of the published records (see note) |

Note on `msf`: the MSF records on `main` were written before v1.5 and have no v2 fields (`state`, `pdr_offered`,
`formed`, …); their `collapse` is the v1 verdict. Every field they do have is identical in the rerun, and their
`collapse` equals the rerun's `collapse_v1`. The rerun also gives the v2 fields; under v2 MSF's verdicts differ (as
documented on branch `refit-v2-rule`).

Wall clock in the Docker image: `tree16` 1 h 48 min with JOBS = 2, COOJA_JOBS = 2 while two other simulation jobs used
the same 4 vCPUs (the first attempt also ran the R4_stress profile, which is not published; fixed in 6fd0f71, the rerun
reused the finished runs). `msf` 6 min.

Not checked: the `analysis` tier (case studies, generalization analysis, leaderboard) in Docker. The analysis scripts
were rerun natively on branches `refit-v2-rule`, `seeds-30-critical` and `gen-30-seeds`.
