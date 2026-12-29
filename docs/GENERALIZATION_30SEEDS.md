# Generalization topologies with 30 seeds

Date: 2026-12-29. Branch `gen-30-seeds`, based on `seeds-30-critical` (v1.6 model, v2 rule).
Labels: `[VERIFIED]` recomputed here, `[INFERRED]` from other evidence.

**Question:** the three generalization topologies had 5 seeds per cell (`GENERALIZATION_RESULTS.md`, v1.6 numbers in
`METRIC_REVISION_V1_6.md`). Do the order, CSCS and zero-shot M2 results hold with 30?

## 1. Runs `[VERIFIED]`

- T_small_10n, T_dense_24n, T_deep_20n × Minimal, Orchestra RB, static reference × R1_light, R3_heavy × seeds
  4001–4030 × Cooja, 6TiSCH Simulator, TSCH-Sim (patched; on `integration-all` upstream `2fe2cea`): **1 620 runs**, all finished with KPIs. Pinned simulators
  as in `VERSIONS.md` (OpenJDK 25.0.5 from Ubuntu).
- The 270 runs with the published seeds 4001–4005 are identical to the published records in every KPI.
- Records: `benchmark/results_seeds30/<topology>/<scheduler>/{runs.jsonl, scores.json}`. Analysis outputs:
  `benchmark/results_seeds30/generalization/{generalization.json, tables.md}`, figure
  `docs/figures/fig8_multi_topology_generalization_30seeds.png`. The published 5-seed files are unchanged.

## 2. What changes `[VERIFIED]`

Cooja not-healthy counts (Table G-1), 5 → 30 seeds, where the share moved:

| Cell | 5 seeds | 30 seeds |
|---|---|---|
| T_dense_24n Orchestra RB R1 | 4/5 | **19/30** (0.63 [0.46, 0.79]) |
| T_dense_24n Orchestra RB R3 | 5/5 | **18/30** (0.60 [0.42, 0.76]) |
| T_deep_20n static reference R3 | 1/5 (1 nf) | 1/30 (1 nf) |
| T_deep_20n Orchestra RB R3 | 0/5 | 1/30 (1 nf) |

Everything else keeps its verdict: static reference and Orchestra RB 0/30 on T_small_10n and in the other deep/dense
cells, Minimal 0/30 on T_small_10n and 30/30 on T_dense_24n and T_deep_20n.

- The T_dense_24n collapse of Orchestra RB (the `rpl_ns` bug) happens in about 60% of the runs, not 90–100%. With
  the fix of contiki-ng#3355 it is 0/30 in both profiles (branch `rpl-ns-fix-v2`).
- **Order consistency with tree16 (Table G-3):** 5 of 6 cells have the tree16 order (5 seeds: 4 of 6). T_dense_24n R3
  is no longer a tie (Orchestra RB 18/30 vs Minimal 30/30). T_deep_20n R3 still differs: static reference and
  Orchestra RB are both at 1/30, and the healthy PDR (1.0000 vs 1.0013) decides; with PDR compared at 1%
  (`RANK_STABILITY.md`, branch `rank-stability`) latency decides (0.14 vs 0.53 s) and the order is the tree16 one.
- **CSCS tree16 → new topology (Table G-4):** Spearman 0.47 → 0.53 over the 36 pairs, mean |difference| 0.24 → 0.23.
  Update (branch `integration-all`, 2026-12-29): with TSCH-Sim `2fe2cea` (PR #39, `TSCHSIM_PR39.md`) 105 of the 540
  TSCH-Sim records change (Minimal on T_dense_24n and T_deep_20n, a few Orchestra RB). The CSCS Spearman over the 36
  pairs is then 0.48 (0.44 with 5 seeds), mean |difference| 0.26; TSCH-Sim's Minimal CSCS drops (e.g. T_deep_20n
  R1_light 0.10 → 0.03) and the tree16 reference values of TSCH-Sim Minimal R3 drop to 0.03. Cooja orders, M2 and the
  zero-shot numbers are unchanged (only TSCH-Sim rows of the tables move).
- **Zero-shot M2 (Table G-5):** CSPA_healthy 0.87 → **0.83** over all three topologies (T_small_10n 0.89 → 0.84,
  T_dense_24n 0.83 → 0.76, T_deep_20n 0.88 → 0.88); mixture CSPA 0.91 → 0.89; naive 0.18 → 0.31; |P̂ − p| 0.09 → 0.05.
  Per metric (Table G-6): PDR coverage 0.91 → 0.81, latency 0.89 → 0.80, DC 0.69 → 0.71, control 1.00 → 1.00. The
  collapse index c is outside the training range in 18 of 18 cells, as before.

## 3. What this means

- The direction of every generalization claim holds. The zero-shot M2 coverage is lower with more seeds (0.83 vs
  0.87): the 5-seed number was on the optimistic side, as Minimal's tree16 number was (`SEEDS30_CRITICAL_CELLS.md`).
  The 95% intervals cover about 80% of the healthy Cooja runs in PDR and latency on new topologies.
- `[INFERRED]` The narrow intervals are the same problem as on tree16; the scheduler-level LOO residual pool
  (branch `m2-scheduler-variance`) is the candidate fix. Not rerun on these topologies.
- The T_dense_24n numbers in the published tables (4/5, 5/5) overstate how often the `rpl_ns` bug collapses the network.

## 4. Not done

- The leaderboard, `GENERALIZATION_RESULTS.md`, the site and the published fig8 are unchanged.
- M2 with the LOO residual pool on these topologies; Orchestra SB and link-based on these topologies.

## Reproduce

```bash
# scenario seed lists of benchmark/scenarios/generalization/t_*.json set to 4001-4030, in a scratch checkout
for t in t_small_10n t_deep_20n t_dense_24n; do
  python3 benchmark/harness/run_benchmark.py --scenario $t --submissions minimal orchestra dedicated_static \
      --profiles R1_light R3_heavy --seeds 30 --sims 6tisch tschsim cooja -P 2 --max-cooja 2
done
python3 benchmark/scenarios/generalization/analyze_generalization.py
```

Wall clock: about 5 h on 4 vCPU shared with other jobs (T_small_10n 1 h 10 min, T_deep_20n 2 h 20 min,
T_dense_24n 1 h 35 min); the analysis 3 min.
