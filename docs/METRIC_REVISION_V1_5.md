# Metric revision v1.5: collapse rule v2, TSCH-Sim timer fix, static control reference

Date: 2026-12-28. Applies to `benchmark/` results, `LEADERBOARD.md` and the GitHub Pages site from v1.5 on.
Documents up to v1.4.1 (`POC_*_RESULTS.md`, `GENERALIZATION_RESULTS.md`, `CASE_STUDIES_VALIDATION.md`,
`DANISMAN_RAPORU_TR.md`) keep their original numbers; they were computed with the v1 rule and the unpatched TSCH-Sim.

All numbers below come from `benchmark/results/*/*/runs.jsonl` of this version (720 runs: tree16_v3 with 5 schedulers
× 3 profiles × 10 seeds, three generalization topologies with 3 schedulers × 2 profiles × 5 seeds, three simulators each).
The raw logs are the same ones as in v1.4.1; only the KPI step was rerun. Labels: `[VERIFIED]` = recomputed from those
files, `[PROPOSED]` = a design choice, `[HYPOTHESIS]` = an explanation not yet tested.

## 1. Why the rule changed

v1 rule: a run collapses when PDR_net < 0.95 or mean latency > 10 s, with PDR_net = Σrx / Σtx.

`[VERIFIED]` Σtx counts only packets that a node handed to its network stack. A node that never joins, or stops sending
after it loses synchronisation, drops out of both sums. Example from the published runs: tree16_v3, 6TiSCH Minimal,
R3_heavy, seed 3002 in Cooja. Only 2 of the 15 senders sent anything in the measurement window, PDR_net was 1.000 and
v1 called the run healthy; PDR against the offered load was 0.005. Over all 240 Cooja runs, 7 % of the senders per run
were silent on average (the 26.5 % in the 21 December review was measured on the smaller v3 pilot, not on these runs).
`[HYPOTHESIS]` Most silent nodes joined and then fell silent under contention in the single shared cell, because the
not-formed check below catches only a minority of them.

## 2. The v2 rule `[PROPOSED]`

Implemented in `benchmark/harness/kpi_outcome.py`, thresholds in each scenario's `measurement.collapse_rule`.

| Quantity | Definition |
|---|---|
| offered | n_senders × (duration − drain − warm-up) / period: what the scenario asks the senders to send in the window. Nominal: a node's first packet falls at a random offset, so a node can send one packet more and `pdr_offered` can slightly exceed 1 (largest value here: 1.015, in 184 of 720 runs above 1). |
| pdr_offered | received packets generated in the window / offered |
| participation | share of senders that sent at least one packet in the window |
| formed | share of senders that were synchronised and had an RPL parent at some moment before the end of the warm-up |
| state | `not_formed` if formed < 0.8; else `collapsed` if pdr_offered < 0.90 or mean latency > 10 s (or undefined); else `healthy` |

P_collapse counts `not_formed` and `collapsed`. Each run record also keeps `collapse_v1`, the v1 verdict on the same run.

## 3. What moved `[VERIFIED]`

Dataset as published (Contiki-NG and 6TiSCH Simulator unmodified, TSCH-Sim with the timer fix of §4):

| | v1 rule | v2 rule (θ = 0.90) |
|---|---|---|
| Runs not healthy, all 720 | 80 | 139 (60 not formed, 79 collapsed) |
| Runs whose verdict changes | | 61 |
| Cooja (240) | 44 | 53 (17 not formed, 36 collapsed) |
| 6TiSCH Simulator (240) | 14 | 64 (39 not formed, 25 collapsed) |
| TSCH-Sim, patched (240) | 22 | 22 (4 not formed, 18 collapsed) |

Threshold sweep (runs not healthy of 720, formed threshold fixed at 0.8): 108 at θ = 0.80, 122 at 0.85, **139 at 0.90**,
149 at 0.95. The headline is sensitive to θ, and 0.90 is a choice, not a result. Every count on the site therefore says
which rule it uses.

**Correction to the 26 December review notes.** There we reported that the v2 rule changes 160 of 720 runs (73 → 231
not healthy; sweep 115 / 154 / 231 / 297). Those figures used the *unpatched* TSCH-Sim, whose timer bug lowers the
offered load and alone produced 110 v2 collapses in TSCH-Sim. With the patched TSCH-Sim the effect of the new rule is
the 61 runs above.

### Cooja cells whose count changes (10 seeds tree16_v3, 5 seeds elsewhere)

| Scenario / profile | Scheduler | v1 | v2 |
|---|---|---|---|
| tree16_v3 / R1_light | 6TiSCH Minimal | 2/10 | 4/10 (1 not formed) |
| tree16_v3 / R2_mod | 6TiSCH Minimal | 6/10 | 9/10 |
| tree16_v3 / R3_heavy | 6TiSCH Minimal | 8/10 | 10/10 |
| T_deep_20n / R1_light | 6TiSCH Minimal | 3/5 | 5/5 (2 not formed) |
| T_deep_20n / R3_heavy | static control | 0/5 | 1/5 (1 not formed) |
| T_dense_24n / R1_light | Orchestra RB | 5/5 | 4/5 |

No Orchestra variant collapses in Cooja on tree16_v3 under either rule. With 30 seeds on tree16_v3, Minimal in Cooja is
13/30 not healthy at R1_light (v1: 8/30) and 30/30 at R3_heavy (v1: 26/30); Orchestra RB stays 0/30 in all three
simulators at R1_light and R3_heavy.

### Ranking

The rank key is now lower P_collapse → higher healthy pdr_offered → lower healthy latency (Cooja only). On tree16_v3,
the order among the three Orchestra variants changes in every profile. Their P_collapse is 0 in all cases, so the
order is set by differences in the third decimal of healthy pdr_offered or in latency, which are well inside the
seed-to-seed spread. `[HYPOTHESIS]` That order is not meaningful at n = 10, and the site should not be read as
ranking the Orchestra variants against each other.

### What stays on the v1 rule

- The M2 calibration, the V4 collapse index, the Paper Metric Translator and the case studies
  (`benchmark/case_studies/`) were fitted on v1 verdicts and are **not refitted** in v1.5. The zero-shot M2 part of
  the generalization analysis uses `collapse_v1` so that it matches the frozen model; its numbers are unchanged
  (CSPA_healthy 0.90, mixture 0.89, naive 0.18).
- Refitting them on the v2 rule is open work. The 26 December check already showed that M2 has no clear advantage
  over a simulator-free baseline on CRPS and interval score; this revision does not change that.
- **Update v1.6:** done; all of them are now fitted and scored on the v2 rule. See
  [`METRIC_REVISION_V1_6.md`](METRIC_REVISION_V1_6.md).

## 4. TSCH-Sim timer fix `[VERIFIED]`

TSCH-Sim's timer queue (`heap.mjs`) can return timers late, so periodic application packets are delayed and fewer are
generated than the scenario asks for. Patch: `patches/tsch-sim-heap-fix.patch`; report: edi-riga/tsch-sim#37. All
TSCH-Sim results from v1.5 on use the patched simulator (README, Setup). Under the v1 rule the fix changes 2 of the
33 TSCH-Sim cells: tree16_v3 Minimal R3_heavy 0/10 → 6/10 (17/30 with 30 seeds) and T_deep_20n Minimal R1_light
0/5 → 1/5.

Update 2026-12-29: the TSCH-Sim maintainer confirmed the bug (and the second reported problem, stale heap positions of
removed timers) and fixed both upstream in PR #38 (merge commit `52a55b2`). The upstream fix is the same algorithm as
our patch (the moved element is sifted up, then down) and gives identical results on all 320 TSCH-Sim runs, so the
benchmark now pins TSCH-Sim to `52a55b2` without a local patch (`docs/TSCHSIM_UPSTREAM_FIX.md`).

Update 2026-12-29 (branch `v2-integration`): TSCH-Sim is pinned to `2fe2cea`, which adds upstream PR #39. Of its
changes only one moves results: a packet dropped before it was transmitted no longer raises the link's ETX, as in
Contiki-NG (`link-stats.c`) and the 6TiSCH Simulator. 28 of the 240 published TSCH-Sim runs change, Minimal apart from
a few Orchestra RB latencies; no ranking changes. TSCH-Sim's Minimal is now healthy far more often than in Cooja and the
6TiSCH Simulator (tree16_v3 R3_heavy not healthy 18/30 → 4/30, Cooja 30/30), so its Minimal CSCS falls (tree16_v3
R3_heavy 0.42 → 0.03). Full evaluation: `docs/TSCHSIM_PR39.md`.

## 5. Other known simulator effects in the published cells

- **Contiki-NG bug (contiki-ng#3354, fix #3355).** Orchestra RB collapses in Cooja on T_dense_24n (R1 4/5, R3 5/5)
  because unicast to a former time source blocks the TSCH queue. With the fix both cells were 0/5 in the 26 December
  rerun (counted with the v1 rule; not yet recounted with v2), and no other cell changed. The leaderboard keeps unmodified Contiki-NG at the pinned commit, so these two cells show the bug.
- **6TiSCH Simulator join wait.** All 6TiSCH runs on T_deep_20n are not formed (30/30) because a node waits up to 180 s
  for an EB from a second neighbour before joining (`TSCH_NUM_NEIGHBORS_TO_WAIT = 2`). With the wait set to 1, the
  not-formed runs go from 39 to 0 over all 6TiSCH runs and the mean duty cycle from 5.7 % to 2.5 %. The leaderboard
  keeps the unmodified setting, so CSCS against 6TiSCH on T_deep_20n is near 0 for reasons that have nothing to do
  with the schedulers.

## 6. The static control reference

`benchmark/submissions/dedicated_static` was listed until v1.4.1 as "Dedicated static (centralized, collision-free)"
in category `centralized` and ranked first in every cell.

- What it is: `gen_schedule.py` computes one dedicated uplink cell per (source, hop) and one downlink cell per tree link
  from the scenario's known positions, before the run. Nothing changes during the run, and no controller, 6P or
  PCE is involved. "Centralized" described only how the table was built.
- Why it stays: it is the one configuration in which data packets never compete for the shared cell, so it shows how
  much of a scheduler's collapse is shared-cell contention (tree16_v3: 0 of its 90 runs are not healthy, in every
  simulator and profile). The generalization analysis also needs a third configuration to check whether orders carry over between
  topologies, and the case-study calibration was fitted with it among its five schedulers.
- What changed: it is renamed *Static collision-free schedule (control reference)*, its category is `static`, it carries
  `"reference": true`, and the leaderboard shows it as "ref" without a rank. The `centralized` category was removed from
  `submission.schema.json`: no submission used it, and centralized (PCE-based) scheduling is outside the scope of this
  benchmark.
- On T_deep_20n / R3_heavy, one of its five Cooja runs was not formed, so in the generalization analysis Orchestra RB
  now comes before it in that cell.

## 7. Reproduce

```bash
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 \
    --submissions minimal orchestra orchestra_sender orchestra_link dedicated_static \
    --profiles R1_light R2_mod R3_heavy --seeds 10 -P 8 --max-cooja 4
for s in t_small_10n t_dense_24n t_deep_20n; do
  python3 benchmark/harness/run_benchmark.py --scenario $s --submissions minimal orchestra dedicated_static \
      --profiles R1_light R3_heavy --seeds 5 -P 8 --max-cooja 4
done
python3 benchmark/scenarios/generalization/analyze_generalization.py
python3 benchmark/leaderboard/build_leaderboard.py --pages
```

With existing raw runs under `benchmark/results/runs/`, the harness reuses them and only recomputes KPIs.
