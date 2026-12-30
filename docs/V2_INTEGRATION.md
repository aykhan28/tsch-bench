# Branch `v2-integration`: merge notes

Date: 2026-12-29. `v2-integration` = `refit-v2-rule` (v1.6, v2 collapse rule, refitted translator) + `tschsim-pr39`
(TSCH-Sim pinned to upstream `2fe2cea`, PR #38 heap fix and PR #39 link-penalty fix). Not merged to main: main waits
for the FIT IoT-LAB results and the supervisor's review.

## What this branch changes

- TSCH-Sim `2fe2cea` for all TSCH-Sim runs; 28 of 240 published TSCH-Sim records rerun, five `scores.json` rescored
  (`TSCHSIM_PR39.md`).
- Rebuilt from the records: leaderboard (`LEADERBOARD.md`, `index.html`, `leaderboard.json`), the Pages copy
  `docs/index.html`, `benchmark/results/generalization/{generalization.json,tables.md}`, Fig. 8. Only TSCH-Sim CSCS
  of Minimal (and the CSCS stability summary built from them) change. Rankings, M1, M2, case studies and the zero-shot
  check are unchanged; `analyze_generalization.py` needs the raw 6TiSCH runs of the generalization topologies under
  `benchmark/results/runs/` (Zenodo package `raw/t_*__6tisch.tar.xz`), and with them reproduces `refit-v2-rule`'s
  outputs exactly before the TSCH-Sim change.
- The main-only "under review" note is dropped (README, site), as planned for the v2 merge.
- Docs: `METRIC_REVISION_V1_5.md` §4, `METRIC_REVISION_V1_6.md` §3, `GENERALIZATION_RESULTS.md`, and
  `THREATS_TO_VALIDITY.md` (copied from `threats-validity`, with a new row on TSCH-Sim's sturdier Minimal).
- `benchmark/case_studies/tschsim_pr39/runs30_2fe2cea/`: the 990 TSCH-Sim runs with `2fe2cea` (tree16_v3 seeds
  3001–3030, generalization topologies seeds 4001–4030), records only, for the 30-seed branches below.

## Trial merges of the other pending branches into this branch

Each branch was merged into `v2-integration` (339c4e4) in a scratch checkout and the merge aborted.

| Branch | Text conflicts | What has to be redone after merging |
|---|---|---|
| `seeds-30-critical` | none | Nothing for TSCH-Sim (its 30-seed files hold Cooja and 6TiSCH only). |
| `gen-30-seeds` | none | Its `benchmark/results_seeds30/<gen topology>/*/runs.jsonl` hold TSCH-Sim runs made with `52a55b2`: replace the TSCH-Sim records with those in `tschsim_pr39/runs30_2fe2cea/`, rescore, rerun its 30-seed `analyze_generalization.py` (TSCH-Sim CSCS for Minimal will drop as above). |
| `rank-stability` | none | `cscs_tau.json` uses TSCH-Sim CSCS from the old records; rerun `rank_stability.py` after the merge. Rank results (Cooja only) do not change. |
| `m2-scheduler-variance` | none | none (6TiSCH → Cooja only). |
| `numbering-distribution` | none | none (Cooja and 6TiSCH only). |
| `threats-validity` | `docs/THREATS_TO_VALIDITY.md` | Take this branch's version (it is the `threats-validity` text plus the PR #39 rows). |
| `tests-ci` | none | none: with `tests-ci` merged, all 90 tests pass, including the checks that scores, leaderboard and Pages copy follow from the records. |
| `rpl-ns-fix-v2`, `reproduce-docker`, `foreign-traffic` | none | `reproduce-docker`: `scripts/setup_sims.sh` pins TSCH-Sim to `20890b2` and applies the heap patch; set `TSCHSIM_COMMIT` to `2fe2cea` and remove the patch step (upstream's `heap.mjs` differs from the patch text, so neither `apply --check` would pass; not tried). The smoke tier must then be compared against the rerun TSCH-Sim records of this branch. |
| `tschsim-upstream-pin` | none (already contained) | — |

Branches of other sessions (`testbed-iotlab`, `cooja-twin-grenoble`, `twin-m3-143`) were not tried; they do not touch
the published records.

## Branch `integration-all` (2026-12-29)

`integration-all` = `v2-integration` + every pending branch: `seeds-30-critical`, `gen-30-seeds`, `rank-stability`,
`m2-scheduler-variance`, `numbering-distribution`, `tests-ci`, `rpl-ns-fix-v2`, `reproduce-docker`, `foreign-traffic`,
`threats-validity`, `testbed-scoring` (with `cooja-twin-grenoble` and `twin-m3-143`) and `testbed-iotlab`. Not merged
to main.

Conflicts and how they were resolved:

- `.gitignore` (`reproduce-docker` / `foreign-traffic`): both blocks kept.
- `docs/THREATS_TO_VALIDITY.md`: the `v2-integration` copy (the `threats-validity` text plus the PR #39 rows).
- `docs/VERSIONS.md`: all sections kept, renumbered (§9 FIT IoT-LAB firmware).
- Testbed: `testbed-iotlab` and the twin branches built the `orchestra_fix3355` firmware in two ways with the same
  source change; the patch-file build is kept (`TESTBED_PLAN_IOTLAB.md`, "Two builds"). `runs_night2.txt` keeps the
  order of `runs_all.txt`, the list the campaign runs.

The three redo steps above, done:

- `gen-30-seeds`: its 540 TSCH-Sim records were identical to `52a55b2` runs; 105 change with `2fe2cea` and replace
  them. Scores, the 30-seed generalization tables and the 30-seed Fig. 8 were regenerated; the pipeline reproduces
  `gen-30-seeds`' own outputs exactly before the change (`GENERALIZATION_30SEEDS.md`, update note).
- `rank-stability`: rerun on the merged records; no order or test result changes; the CSCS τ table moves by ≤ 0.01
  (`RANK_STABILITY.md`, update note).
- `reproduce-docker`: `scripts/setup_sims.sh` pins TSCH-Sim to `2fe2cea` without the local patch; the smoke tier
  natively gives 15/15 records identical (Docker: see the update below).

Also: `build_leaderboard.py` now keeps the Cooja twins of the testbed (`scenarios/testbed_twin/`) off the leaderboard;
without that a rebuild would rank the twin scenarios with the benchmark ones.

Checks on this branch: all 171 tests pass (`tests/`, `benchmark/testbed/iotlab/tests/`); the case-study analysis,
the generalization analysis (5 seeds) and the leaderboard rebuild reproduce the committed files exactly (with the
raw 6TiSCH runs from the Zenodo package under `benchmark/results/runs/`).

### Update 2026-12-30

- `testbed-scoring` merged again at `e82f5c6` (IoT-LAB day 1 + night 1 scored, `stall_cause.py` and `late_stops.py`,
  `docs/TESTBED_SCORING.md` §5, results under `benchmark/results/testbed/`). No conflicts. The testbed results are not
  under a `scores.json`, so the leaderboard is unchanged.
- Tests: 176 of 176 pass (`tests/`, `benchmark/testbed/iotlab/tests/`).
- Docker: image rebuilt from `docker/Dockerfile` on this branch (Contiki-NG `0c5e78b9`, 6TiSCH Simulator `5b6e9f28`,
  TSCH-Sim `2fe2cea`, as `scripts/setup_sims.sh` pins them); `docker run … smoke` gives 15 of 15 records identical
  to the published ones. The larger tiers (tree16, generalization, msf) were not rerun in this image.

