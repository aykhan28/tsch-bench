# Revision v1.6: translator model and case studies refitted on collapse rule v2

Date: 2026-12-28. Follows [`METRIC_REVISION_V1_5.md`](METRIC_REVISION_V1_5.md), which introduced the v2 collapse rule
(not formed, or PDR against the offered load < 0.90, or mean latency > 10 s) but left the V4 collapse model, M2, the
Paper Metric Translator, the case studies and the zero-shot part of the generalization analysis on the v1 rule.
From v1.6 on, all of them are fitted and scored on the v2 rule. Labels as in v1.5: `[VERIFIED]` recomputed from the
files in this repository, `[INFERRED]` a value that could not be recomputed and was taken from other evidence,
`[PROPOSED]` a design choice, `[HYPOTHESIS]` an explanation not yet tested.

## 1. Data

No Cooja run was repeated. The Cooja ground truth is the published `runs.jsonl` of v1.5, which already carries the
v2 verdict of every run.

- `[VERIFIED]` The 6TiSCH raw logs that the scripts parse (git-ignored) were regenerated with the unmodified 6TiSCH
  Simulator at the pinned commit: tree16_v3, 5 schedulers × 3 profiles × 10 seeds (150 runs), and the three
  generalization topologies, 3 schedulers × 2 profiles × 5 seeds (90 runs). Every KPI of all 240 runs is identical
  to the published records.
- `[VERIFIED]` MSF and MSF with slotframe length 101 were rerun (2 × 30 runs). Their old records had no
  `offered`/`formed`, so the v2 rule could not be applied to them. All fields of the old records are identical in
  the rerun (the old `collapse` equals the new `collapse_v1`); the new records add the v2 fields.
- V4 training set (pilot_v3, Minimal, R1–R4, 10 seeds, Cooja and 6TiSCH): v2 verdicts in
  [`benchmark/case_studies/v2_training_states.csv`](../benchmark/case_studies/v2_training_states.csv), with the source of each row.
  - `[VERIFIED]` R1–R3 (60 runs): the pilot runs are the same runs as tree16_v3 Minimal in the benchmark (PDR_net and
    latency identical in all 60), so their v2 verdict is taken from the benchmark records.
  - `[VERIFIED]` R4_stress (20 runs) is not in the benchmark. PDR against the offered load was computed in the
    26 December review from the raw logs with the same `offered` formula. All 10 Cooja runs and 9 of the 10 6TiSCH
    runs have PDR_offered < 0.90, so their verdict does not depend on `formed`.
  - `[INFERRED]` 6TiSCH R4_stress seed 3004 (PDR_offered 0.903, latency 3.0 s) is counted healthy, which needs
    formed ≥ 0.8. Its join_600 is 0.933, and formed = join_600 = 0.933 in all 30 6TiSCH Minimal runs of R1–R3.

| Training runs not healthy | R1_light | R2_mod | R3_heavy | R4_stress |
|---|---|---|---|---|
| Cooja, v1 rule | 2/10 | 6/10 | 8/10 | 8/10 |
| Cooja, v2 rule | 4/10 | 9/10 | 10/10 | 10/10 |
| 6TiSCH, v1 rule | 0/10 | 0/10 | 0/10 | 1/10 |
| 6TiSCH, v2 rule | 5/10 | 9/10 | 8/10 | 9/10 |

With the v2 rule, the healthy mode of the V4 model rests on 7 Cooja runs (6 at R1, 1 at R2), against 14 with v1.

## 2. Changes to the method

1. `[PROPOSED]` `analyze_case_studies.py --rule v2` (default) uses the v2 verdict everywhere: V4 training labels,
   the 6TiSCH index feature `src_collapse`, the choice of healthy 6TiSCH and Cooja runs in M2, and the scores.
   `--rule v1` reproduces v1.5. `analyze_generalization.py` reads the rule from `translator_model.json`.
2. `[PROPOSED]` A (scheduler, profile) cell with no healthy Cooja run is left out of the M2 healthy-mode calibration.
   Before, `healthy_vals()` fell back to all runs of such a cell, which puts collapsed runs into a healthy-mode fit.
   Under v1 no cell was affected. Under v2 one is: Minimal R3_heavy (0/10 healthy). The fallback variant is reported
   below as a sensitivity check.
3. `[VERIFIED]` The M1 random seed came from Python's `hash()` of a tuple of strings, which changes from one process to
   the next; this is why earlier reruns gave slightly different Monte Carlo numbers. It is now `zlib.crc32`. With
   `--rule v1`, the c index, all features, the calibration and the whole translator model are identical to v1.5;
   the Monte Carlo aggregates differ by at most 0.01 (Minimal M1 CSPA 0.958 published, 0.967 now). All v1 numbers
   below are from this deterministic v1 rerun, so the v1 → v2 differences come from the rule alone.
4. `[VERIFIED]` With the refitted (v2) translator model, the zero-shot part of the generalization analysis uses the
   v2 rule. With the v1.5 translator model, the updated `analyze_generalization.py` reproduces the published v1.5
   `generalization.json` and `tables.md` byte for byte.

## 3. Results `[VERIFIED]`

### Training range and calibration (tree16_v3)

| | v1 rule | v2 rule |
|---|---|---|
| c of the training regimes R1 / R2 / R3 / R4 | −1.30 / −0.57 / +0.60 / +1.27 | −1.52 / −0.27 / +0.75 / +1.03 |
| M2 slope b, PDR [95% CI] | 0.89 [0.69, 1.21] | 0.89 [0.74, 1.00] |
| M2 slope b, latency | 0.84 [0.49, 0.97] | 0.86 [0.76, 1.07] |
| M2 slope b, duty cycle | −0.09 [−0.47, 0.77] | **−0.91 [−1.13, −0.28]** |
| M2 slope b, control | −0.52 [−1.76, 0.17] | −0.73 [−2.74, 0.84] |

### Cross-simulator prediction accuracy, 6TiSCH → Cooja (Table CS-3)

CSPA = share of the Cooja runs inside the 95% predictive interval, mean over PDR, latency, DC and control. M2 is
leave-one-scheduler-out; M1 is in-sample for Minimal.

| Scheduler | M1 CSPA v1 → v2 | M2 CSPA v1 → v2 | M2 v2 with fallback | naive | \|P̂−p\| v1 → v2 |
|---|---|---|---|---|---|
| Minimal | 0.97 → 0.97 | 0.80 → 0.97 | 0.97 | 0.21 | 0.10 → 0.05 |
| Orchestra RB | 0.75 → 0.33 | 0.99 → **0.50** | 1.00 | 0.06 | 0.02 → 0.00 |
| Orchestra SB | 0.75 → 0.07 | 1.00 → 1.00 | 1.00 | 0.04 | 0.01 → 0.00 |
| Orchestra link-based (Case B) | 0.75 → 0.08 | 1.00 → 0.99 | 1.00 | 0.03 | 0.01 → 0.00 |
| Static control reference | 0.75 → 0.33 | 1.00 → **0.75** | 1.00 | 0.30 | 0.01 → 0.00 |

Per metric, M2 under v2: Orchestra RB held out has latency and DC coverage 0.00 (v1: 0.97 and 1.00); the static
control reference has DC coverage 0.00 (v1: 1.00); Minimal goes from 0.63 / 0.90 / 1.00 / 0.67 to
1.00 / 0.97 / 0.93 / 1.00 (PDR / latency / DC / control). Minimal's collapse Brier score goes from 0.198 to 0.113
(P̂ 0.49 / 0.87 / 0.97 against 4/10, 9/10, 10/10 in Cooja).

### Case A: MSF (6TiSCH only, no Cooja ground truth)

| | v1 rule | v2 rule |
|---|---|---|
| 6TiSCH runs not healthy, L = 29, R1 / R2 / R3 | 4/10 · 5/10 · 5/10 | 8/10 · 9/10 · 10/10 (none not formed) |
| 6TiSCH runs not healthy, L = 101 | 0/10 · 0/10 · 0/10 | 5/10 · 9/10 · 6/10 (all not formed) |
| c, L = 29 (training range above) | +11.9 / +11.5 / +9.7 | +9.8 / +9.1 / +7.4 |
| M1 P̂_collapse, L = 29 | 1.00 / 1.00 / 0.99 | 1.00 / 1.00 / 1.00 |
| M2 healthy-mode PDR, L = 29, R1, median [95% PI] | 92.1% [84.7, 95.5] | 94.7% [93.6, 96.1] |

- MSF is still far outside the training range, so P̂_collapse ≈ 1 remains an extrapolation, not a prediction.
- The v1 observation that slotframe length 101 removes MSF's collapses does not hold under v2: with L = 101, more than
  half of the runs are not formed by the end of the warm-up. `[HYPOTHESIS]` This is slower joining with a longer
  slotframe (fewer shared cells per second), not congestion.
- At L = 29, R3_heavy, no 6TiSCH MSF run is healthy, so its 6TiSCH "healthy" median is taken over all runs
  (`src_n_healthy = 0` in `case_studies.json`).

### Generalization, zero-shot M2 on three new topologies (Tables G-5, G-6)

| | v1 rule | v2 rule |
|---|---|---|
| CSPA healthy (M2), all three | 0.90 | 0.87 |
| CSPA mixture (M2 + V4-C1) | 0.89 | 0.91 |
| CSPA naive | 0.18 | 0.18 |
| \|P̂−p\| | 0.13 | 0.09 |
| Median rel. error, latency: M2 / naive | 19% / 14% | 17% / 18% |
| Median rel. error, DC: M2 / naive | 71% / 46% | 132% / 20% |

## 4. What this means

- `[VERIFIED]` M1 (V4 transfer trained on Minimal) is not usable for the other schedulers under v2: their c lies
  far outside the training range (≈ −8 against [−1.5, 1.0]) and the healthy mode is fitted on 7 runs.
- `[VERIFIED]` M2 depends on which cells enter the calibration. Leaving out the one cell without a healthy Cooja run
  drops the held-out coverage of Orchestra RB and the static reference sharply; with the old fallback the coverage
  looks better only because collapsed runs widen the intervals. With five similar schedulers, leave-one-scheduler-out
  is a weak test.
- `[VERIFIED]` Duty cycle does not translate: the refitted slope is negative, and zero-shot the M2 DC error (132%)
  is much worse than taking the 6TiSCH value as it is (20%). The 26 December finding that M2 has no clear advantage
  over a simulator-free baseline still stands.
- The translator page now expects `src_collapse` as the share of 6TiSCH runs that are not healthy under the v2
  rule, which needs PDR against the offered load and the formed share, not only PDR_net.

### TSCH-Sim with PR #39 (branch `v2-integration`)

On `v2-integration` the v2 refit is combined with TSCH-Sim `2fe2cea` (upstream PR #39, `docs/TSCHSIM_PR39.md`).
M1, M2, the case studies and the zero-shot check take the 6TiSCH Simulator as their only source, so none of their
numbers changes (checked: `analyze_generalization.py` reproduces every M2 and V4 value; only TSCH-Sim CSCS move). What
changes is the TSCH-Sim CSCS of Minimal in the leaderboard and in Table G-4: e.g. T_small_10n R3_heavy, tree16
reference 0.42 → 0.03, and the CSCS stability summary (Spearman tree16 vs new topologies 0.47 → 0.44, mean |Δ| 0.245 →
0.279). Fig. 8 was regenerated. TSCH-Sim's Minimal is now sturdier than in Cooja and the 6TiSCH Simulator; the cause
is not known and is listed as an open threat.

## 5. Not done

(`docs/figures/fig8_multi_topology_generalization.png` was regenerated with the v2 model; panel (d) and (e) show
the numbers of §3.)

- The bodies of `CASE_STUDIES_VALIDATION.md` and `GENERALIZATION_RESULTS.md` keep their v1 numbers; each has a note
  pointing here.
- The live GitHub Pages site was not checked after the push.

## 6. Reproduce

```bash
# 6TiSCH raw logs (Cooja records are reused from runs.jsonl)
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 --submissions minimal orchestra orchestra_sender \
    orchestra_link dedicated_static --profiles R1_light R2_mod R3_heavy --seeds 10 --sims 6tisch -P 4
for s in t_small_10n t_dense_24n t_deep_20n; do
  python3 benchmark/harness/run_benchmark.py --scenario $s --submissions minimal orchestra dedicated_static \
      --profiles R1_light R3_heavy --seeds 5 --sims 6tisch -P 4
done
python3 benchmark/case_studies/run_msf.py --submission msf -P 4
python3 benchmark/case_studies/run_msf.py --submission msf_l101 -P 4
python3 benchmark/case_studies/analyze_case_studies.py            # --rule v1 for the v1.5 model
python3 benchmark/scenarios/generalization/analyze_generalization.py
python3 benchmark/leaderboard/build_leaderboard.py --pages
```

`run_benchmark.py --sims 6tisch` rewrites `runs.jsonl` with the 6TiSCH runs only. Run the analysis on the
published records (`git checkout -- benchmark/results` after the reruns); here the reruns were made in a separate
checkout and only the raw logs were shared.
