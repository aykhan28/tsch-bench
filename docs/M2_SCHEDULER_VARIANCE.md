# M2 predictive intervals with a scheduler-level variance term

Date: 2026-12-29. Branch `m2-scheduler-variance`, based on `seeds-30-critical`.
Labels: `[VERIFIED]` computed here, `[INFERRED]` from other evidence, `[PROPOSED]` a suggestion.

**Question** (`SEEDS30_CRITICAL_CELLS.md` §5): the v1.6 M2 translator misses Orchestra RB completely in latency and duty
cycle (coverage 0.00 with 30 seeds) and the static reference in duty cycle. Its 95% intervals use only the residuals of
the training fit. Does a scheduler-level variance term fix this, and at what cost in width?

## 1. Method `[VERIFIED]`

Script: [`benchmark/case_studies/m2_interval_variants.py`](../benchmark/case_studies/m2_interval_variants.py). It keeps
all of v1.6 M2 (M1 collapse probability and collapse mode, transforms, cluster bootstrap of (a, b),
leave-one-scheduler-out) and changes only the residual of the healthy mode:

| Variant | Predictive residual | Tuning |
|---|---|---|
| `within` (v1.6) | a run-level residual of the training fit | none |
| `sched_loo` | for each training scheduler s′, refit without s′ and keep the residuals of s′'s runs; draw s′ uniformly, then one of its residuals (jackknife+-style, at scheduler level) | none |
| `sched_re` | random scheduler intercept: τ² by method of moments from the scheduler means of the training residuals; τ·t(K−1) plus a within-scheduler residual (K = 4 training schedulers) | none |

Everything is estimated from the four training schedulers of each fold; nothing is tuned on the held-out scheduler.
The three variants share one random-number scheme, so the `within` column differs from the published v1.6 numbers by
Monte Carlo noise only (Minimal 0.95 vs 0.97 with 10 seeds, 0.88 vs 0.89 with 30; every other scheduler identical).
Data: the published 10 seeds and the 30-seed records of `seeds-30-critical`; the 6TiSCH raw runs were regenerated
here (450 runs, all identical to the committed records).

## 2. Result `[VERIFIED]`

CSPA (mean 95% coverage over PDR, latency, DC, control), held-out scheduler:

| Held out | v1.6, 10 seeds | LOO pool, 10 | random intercept, 10 | v1.6, 30 seeds | LOO pool, 30 | random intercept, 30 |
|---|---|---|---|---|---|---|
| Minimal | 0.95 | 0.97 | 0.97 | 0.88 | 0.88 | 0.88 |
| Orchestra RB | **0.50** | **0.75** | 0.50 | **0.50** | **0.75** | **0.75** |
| Orchestra SB | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| Orchestra link-based | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| Static reference | **0.75** | **1.00** | **1.00** | **0.75** | **1.00** | **1.00** |

Width of the 95% interval relative to v1.6 (mean over metrics and profiles, transformed scale): LOO pool 1.8–3.7×,
random intercept 1.5–2.2× (Minimal 1.0× in both: its intervals are dominated by the collapse mixture).
Mean interval score (Gneiting–Raftery, α = 0.05, lower is better) over all held-out schedulers and metrics:
10 seeds 2.76 → 2.25 (LOO) / 2.42 (RE); 30 seeds 2.76 → 2.63 / 2.51.
Per-metric tables: [`results_m2_pi/seeds10/`](../benchmark/case_studies/results_m2_pi/seeds10/m2_pi_variants.md),
[`results_m2_pi/seeds30/`](../benchmark/case_studies/results_m2_pi/seeds30/m2_pi_variants.md).

- **Duty cycle is fixed.** Orchestra RB DC coverage 0.00 → 1.00 and static-reference DC 0.00 → 1.00 with the LOO pool
  (10 and 30 seeds) and with the random intercept (30 seeds; with 10 seeds the method-of-moments τ is too small for RB
  DC, coverage stays 0.00).
- **Orchestra RB latency is not fixed by either variant** (coverage 0.00 in all six runs). The LOO interval widens from
  [0.175, 0.205] s to [0.138, 0.246] s (R1, 30 seeds); the Cooja runs are at 0.30–0.36 s.
- The price is wider intervals for every scheduler, about 2× on average.
- With the receiver hash of the RB port changed to Contiki-NG's (§3a), the LOO pool also covers Orchestra RB latency
  (CSPA 1.00).

## 3. Why Orchestra RB latency cannot be covered `[VERIFIED]` / `[INFERRED]`

Cooja / 6TiSCH ratio of the median latency, R1, 30 seeds: Orchestra RB **1.62** (0.324 / 0.200 s); SB 0.95, link-based
0.95, static 0.98. In latency the four training schedulers sit on the calibration line (LOO offsets −0.11 … +0.04 on
the log scale; method-of-moments τ = 0). Any variance term estimated from them is near zero in latency, so no
calibration fitted on these schedulers can predict a 62% offset for a fifth one. `[INFERRED]` The offset is a property
of the 6TiSCH Simulator *port* of Orchestra RB (fidelity `port` in `submission.json`), whose latency is 0.20 s while
the native Contiki-NG RB runs at 0.32 s; SB and link-based, also ports, do not show it. Where the port and the native
implementation differ in timing, no cross-scheduler translator will see it.

Where the offset comes from `[VERIFIED]`: median node latency by hop count, seeds 3001–3010:

| Profile | Orchestra RB, Cooja (hop 1 / 2 / 3 / 4) | Orchestra RB, 6TiSCH port | Orchestra SB, 6TiSCH port |
|---|---|---|---|
| R1_light | 0.10 / 0.26 / 0.39 / 0.53 s | 0.12 / 0.16 / 0.21 / 0.28 s | 0.10 / 0.24 / 0.36 / 0.48 s |
| R3_heavy | 0.11 / 0.30 / 0.41 / 0.53 s | 0.16 / 0.19 / 0.25 / 0.26 s | 0.10 / 0.24 / 0.35 / 0.49 s |

The first hop costs the same; every further hop costs about 0.14 s in Cooja (close to the expected wait for the
next receiver's cell in a 17-slot unicast slotframe of 10 ms slots) but only about 0.04–0.05 s in the RB port. The SB port
does not show this. The cause is the receiver hash of the port (§3a).

### 3a. Cause found and tested: the receiver hash of the port `[VERIFIED]`

In Contiki-NG the RB unicast cell of a receiver is `ORCHESTRA_LINKADDR_HASH(addr) % 17`, and the hash is the last byte
of the link-layer address, i.e. the Cooja node id. In tree16_v3 node ids grow with depth, so a relay that received in its
own slot waits for its parent's (smaller) slot: on average **11.9 slots** per relay hop (computed from the topology). The
published port uses the MSF SAX hash instead (`slot = 1 + h mod 16`), which gives **5.5 slots** per relay hop on the same
tree (computed from the port's cells in the 6TiSCH log). That matches the measured per-hop costs above (≈ 0.14 s vs
≈ 0.04–0.05 s).

Test: [`benchmark/case_studies/rb_port_contiki_hash/`](../benchmark/case_studies/rb_port_contiki_hash/) is the same
port with Contiki-NG's hash (`slot = (mote id + 1) mod 17`, channel offset `hash mod 2 + 2`). 30 new 6TiSCH runs
(R1–R3, seeds 3001–3010, all healthy):

| Profile | median latency: published port | port with Contiki hash | Cooja (native) | DC: port / Contiki-hash port / Cooja |
|---|---|---|---|---|
| R1_light | 0.194 s | 0.349 s | 0.316 s | 2.12% / 2.12% / 2.76% |
| R2_mod | 0.221 s | 0.380 s | 0.336 s | 2.13% / 2.13% / 2.76% |
| R3_heavy | 0.229 s | 0.408 s | 0.346 s | 2.14% / 2.14% / 2.77% |

The Cooja/6TiSCH latency ratio goes from about 1.6 to 0.85–0.91 (SB and link-based: 0.95). The DC gap is unchanged.

M2 with this port as the RB source (10 seeds, [`results_m2_pi/seeds10_rb_contiki_hash/`](../benchmark/case_studies/results_m2_pi/seeds10_rb_contiki_hash/m2_pi_variants.md)):

| Held out | v1.6 intervals | LOO pool | random intercept |
|---|---|---|---|
| Orchestra RB: CSPA (latency coverage) | 0.66 (0.63) | **1.00 (1.00)** | 0.67 (0.70) |
| Static reference: CSPA | 0.50 | 0.95 | 1.00 |
| Minimal / SB / link-based: CSPA | 0.96 / 1.00 / 0.99 | 0.97 / 1.00 / 1.00 | 0.97 / 1.00 / 1.00 |

With the hash fixed and the LOO pool, every held-out scheduler is at 0.95 or above. (With the v1.6 intervals the
static reference drops from 0.75 to 0.50, because the RB cells now pull the control-rate calibration; the LOO pool
absorbs that.)

Checked and ruled out `[VERIFIED]`: the Contiki-NG `rpl_ns` bug (#3354). With the fix of #3355 (commit 0ed144530)
applied to the pinned Contiki-NG, all 30 tree16_v3 Orchestra RB Cooja runs (3 profiles × seeds 3001–3010) are identical
in every KPI to the published runs, so the RB latency offset is not caused by that bug. Details and the T_dense_24n recount, where the bug does matter: `RPL_NS_FIX_V2.md` on branch `rpl-ns-fix-v2`.

## 4. Recommendation `[PROPOSED]`

- Use the scheduler-level LOO residual pool for the translator's intervals. It has no tuning parameter and no
  distributional assumption, it works with 10 seeds, it fixes the DC misses and lowers the mean interval score; the
  intervals become about 2–3× wider.
- Change the published Orchestra RB port to Contiki-NG's receiver hash (§3a). This removes a declared deviation; it
  needs a rerun of the RB 6TiSCH cells on all topologies and changes the RB CSCS values on the leaderboard. Not done
  here; for the author to decide.
- State on the translator page that it covers schedulers whose 6TiSCH implementation behaves like their Contiki-NG
  implementation.
- A port-conformance check (same scenario, compare per-link slot timing between the port and the native firmware)
  would catch such cases before they reach the calibration. Not done.
- Not changed: `analyze_case_studies.py`, `translator_model.json`, the site. Adopting the LOO pool means adding the
  `sched_loo` residual model there and regenerating the translator and case-study tables.

## Reproduce

```bash
# results tree with tree16_v3 runs.jsonl (Cooja + 6TiSCH, 30 seeds) and the raw 6TiSCH runs under runs/
python3 benchmark/case_studies/m2_interval_variants.py --results-dir <tree> --src-seeds 3001-3010 --cooja-seeds 3001-3010 \
    --out benchmark/case_studies/results_m2_pi/seeds10
python3 benchmark/case_studies/m2_interval_variants.py --results-dir <tree> --src-seeds 3001-3030 --cooja-seeds 3001-3030 \
    --out benchmark/case_studies/results_m2_pi/seeds30
```

Here `<tree>` held `benchmark/results_seeds30/tree16_v3/` and the 6TiSCH raw runs regenerated with
`run_benchmark.py --scenario tree16_v3 ... --seeds 30 --sims 6tisch` (scenario seed list set to 3001–3030). About 4 min
per seed set on 4 vCPU.
