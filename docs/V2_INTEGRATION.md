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
