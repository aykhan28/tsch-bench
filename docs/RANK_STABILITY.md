# How stable is the leaderboard ranking?

Date: 2026-12-29. Branch `rank-stability` (based on `seeds-30-critical`). Nothing on the leaderboard or the site is
changed; this is an analysis and a proposal.
Labels: `[VERIFIED]` computed here from the committed run records, `[PROPOSED]` a method suggestion.

**Reviewer question:** "With 5–10 seeds per cell, are the rank differences between the Orchestra variants real?"

Script: [`benchmark/leaderboard/rank_stability.py`](../benchmark/leaderboard/rank_stability.py).
Outputs: [`benchmark/leaderboard/rank_stability/`](../benchmark/leaderboard/rank_stability/).
Method: Cooja records only, as for the leaderboard. Seeds of each scheduler are resampled (bootstrap, B = 2000) and the
leaderboard key is recomputed (P_collapse, then healthy median PDR against the offered load, then healthy median
latency). Pairwise: Fisher's exact test on P_collapse, two-sided Mann–Whitney U on healthy PDR and latency, Holm
correction over all tests of a cell. Ties share a rank.

## 1. The published tree16_v3 order among the Orchestra variants rests on noise in PDR `[VERIFIED]`

| Profile | Published order (10 seeds) | Decided by | P(same order under seed resampling) |
|---|---|---|---|
| R1_light | SB > link-based > RB > Minimal | SB vs link: PDR 1.0034 vs 1.0017 (Holm p = 1) | 0.29 |
| R2_mod | SB > RB > link-based > Minimal | PDR 1.0028 vs 1.0006 vs 0.9994 (Holm p = 1) | 0.44 |
| R3_heavy | link-based > SB > RB > Minimal | latency 0.214 / 0.269 / 0.346 s (Holm p = 0.002) | 0.49 |

- The first two places in R1 and R2 are decided by differences of 0.1–0.3 percentage points in the healthy median PDR.
  None of them is significant. Healthy PDR against the offered load exceeds 1 in 58% of healthy Cooja runs (up to
  1.015): packets offered just before the end of the warm-up are delivered inside the measurement window. Differences
  of this size are measurement-window noise, not scheduler quality.
- With 30 seeds (`benchmark/results_seeds30/`) the published key flips the R3 winner: Orchestra RB becomes #1 on a
  PDR of 1.0009 vs 1.0000 although it has the highest latency of the three (0.35 s vs 0.21 s for link-based).
- The latency differences between the three variants are large and significant in every profile: link-based ≈ 0.21 s,
  SB ≈ 0.27 s, RB ≈ 0.32–0.35 s (Holm p ≤ 0.004 with 10 seeds, ≤ 1e-9 with 30).
- Minimal is last in every profile with every key (P_collapse 0.40 / 0.90 / 1.00 with 10 seeds). With 10 seeds its
  R1 gap to the Orchestra variants (4/10 vs 0/10) is not significant after Holm correction (p = 1; uncorrected Fisher
  p = 0.087); with 30 seeds it is (13/30 vs 0/30, Holm p = 6e-4).

## 2. Comparing PDR at 1% resolution makes the ranking stable `[VERIFIED]` / `[PROPOSED]`

`[PROPOSED]` Compare the healthy PDR in the key after capping at 1 and rounding to 0.01 (one percentage point, the
size of the window effect above). The rest of the key is unchanged.

| Profile | Order (10 seeds and 30 seeds) | P(same order), 10 seeds | P(same order), 30 seeds |
|---|---|---|---|
| R1_light | link-based > SB > RB > Minimal | 0.95 | 1.00 |
| R2_mod | link-based > SB > RB > Minimal | 0.92 | 1.00 |
| R3_heavy | link-based > SB > RB > Minimal | 1.00 | 1.00 |

- Every adjacent pair is then decided by a significant difference (latency, or P_collapse for Minimal).
- Overall tree16_v3 order would become: link-based (mean rank 1.0), SB (2.0), RB (3.0), Minimal (4.0), instead of the
  published SB (1.33), link-based (2.00), RB (2.67), Minimal (4.00).
- The generalization topologies keep their order (T_small_10n is then decided by latency, P(same order) 1.00), and the T_dense_24n R3
  tie stays a tie. Their 5-seed cells are less stable (e.g. T_dense_24n R1: Orchestra 4/5 vs Minimal 5/5 collapsed,
  P(same order) 0.66), see `rank_stability_res001.md`.

## 3. What this means

- The leaderboard should say that the three Orchestra variants are not separated by PDR, and that latency separates
  them. Either adopt the 1% resolution (or any tie rule on PDR fixed in advance) or show rank-probability columns.
- `[PROPOSED]` Show P(rank) or a "statistically tied" marker next to each rank on the site, from this script.
- Not done: the leaderboard, `LEADERBOARD.md` and the site are unchanged; the 0.01 resolution is a proposal that the
  author should decide on before it is used for the published ranking. It was chosen from the size of the window
  effect, not by trying values against the result.

## 4. CSCS and its scale parameter τ `[VERIFIED]`

CSCS maps each Wasserstein distance through exp(−W1/τ) with τ = 1 on the transformed scale, a choice without an
external criterion. [`benchmark/metrics/cscs_tau_sensitivity.py`](../benchmark/metrics/cscs_tau_sensitivity.py)
recomputes all 66 published CSCS values (9 scenario/profile combinations × 2 source simulators = 18 groups) for τ = 0.25 … 4:

| τ | Spearman with τ = 1 | mean CSCS | groups in which the scheduler order by CSCS changes |
|---|---|---|---|
| 0.25 | 0.98 | 0.41 | 4 / 18 |
| 0.5 | 0.99 | 0.50 | 3 / 18 |
| 1 | 1 | 0.59 | — |
| 2 | 1.00 | 0.68 | 1 / 18 |
| 4 | 1.00 | 0.73 | 1 / 18 |

The level of CSCS depends on τ (mean 0.41 to 0.73), so a CSCS value should not be read against a fixed bar such as
"0.7 is good"; the order of schedulers by CSCS is nearly unchanged. Statements that compare CSCS across schedulers are
robust to τ; statements about an absolute CSCS level are not.

## 5. Rankings against the collapse threshold θ `[VERIFIED]`

v1.5 showed that the *counts* of not-healthy runs depend on θ (the PDR-against-offered threshold). The orders
(Cooja, RB/SB/link = Orchestra receiver-based / sender-based / link-based, "=" a tie):

| Key | Cell | θ = 0.80 | 0.85 | 0.90 (published) | 0.95 |
|---|---|---|---|---|---|
| exact PDR | tree16_v3 R1 | SB > link > RB > Minimal | same | same | same |
| exact PDR | tree16_v3 R2 | SB > RB > link > Minimal | same | same | RB > SB > link > Minimal |
| exact PDR | tree16_v3 R3 | link > SB > RB > Minimal | same | same | same |
| PDR at 1% | tree16_v3 R1, R3 | link > SB > RB > Minimal | same | same | same |
| PDR at 1% | tree16_v3 R2 | link > SB > RB > Minimal | same | same | RB > link > SB > Minimal |
| both | T_dense_24n R1 | RB > Minimal | same | same | Minimal = RB |
| both | T_dense_24n R3 | RB > Minimal | same | Minimal = RB | Minimal = RB |
| both | T_small_10n, T_deep_20n (R1, R3) | RB > Minimal | same | same | same |

- Between θ = 0.80 and 0.90 no order changes in tree16_v3. At 0.95 one SB and one link-based run of R2 count as
  collapsed (1/10 each), which puts RB first in R2: a one-run effect.
- On T_dense_24n the Orchestra RB vs Minimal order depends on θ, because Orchestra RB collapses there in 4–5 of 5 Cooja
  runs (the Contiki-NG `rpl_ns` bug, `METRIC_REVISION_V1_5.md` §5).
- Files: `rank_stability_theta<θ>[_res001].{json,md}`.

Update (branch `integration-all`, 2026-12-29): the τ table is recomputed with TSCH-Sim `2fe2cea` (PR #39); mean CSCS
moves by at most 0.01 and no order count changes. `rank_stability_seeds30*` now also cover the three generalization
topologies with 30 seeds (from `gen-30-seeds`); the tree16 bootstrap probabilities there move by up to 0.02 because
the resampling stream now runs through more cells; no order or test result changes.

## Reproduce

```bash
python3 benchmark/leaderboard/rank_stability.py                                   # published key, 10/5 seeds
python3 benchmark/leaderboard/rank_stability.py --pdr-resolution 0.01 --tag _res001
python3 benchmark/leaderboard/rank_stability.py --results benchmark/results_seeds30 --tag _seeds30
python3 benchmark/leaderboard/rank_stability.py --results benchmark/results_seeds30 --pdr-resolution 0.01 --tag _seeds30_res001
python3 benchmark/metrics/cscs_tau_sensitivity.py
for t in 0.80 0.85 0.95; do
  python3 benchmark/leaderboard/rank_stability.py --theta $t --tag _theta$t
  python3 benchmark/leaderboard/rank_stability.py --theta $t --pdr-resolution 0.01 --tag _theta${t}_res001
done
```
