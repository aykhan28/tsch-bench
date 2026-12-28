# Orchestra RB with the contiki-ng#3355 fix, counted with the v2 rule

Date: 2026-12-29. Branch `rpl-ns-fix-v2` (based on `main` 89c9478). Labels: `[VERIFIED]` computed here.

`METRIC_REVISION_V1_5.md` §5 left open: "With the fix both [T_dense_24n] cells were 0/5 in the 26 December rerun
(counted with the v1 rule; not yet recounted with v2)". This closes it, and checks two more things: whether the fix
changes anything on tree16_v3, and whether it explains Orchestra RB's latency gap between Cooja and the 6TiSCH Simulator
(`M2_SCHEDULER_VARIANCE.md` on branch `m2-scheduler-variance`).

Setup: Contiki-NG at the pinned commit 0c5e78b9 with only commit 0ed144530 of PR #3355 applied
(`os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c`); Cooja, firmware, scenarios and seeds unchanged.
Records: [`benchmark/results_rpl_ns_fix/`](../benchmark/results_rpl_ns_fix/).

## Results `[VERIFIED]`

| Cell (Cooja, Orchestra RB) | Unmodified Contiki-NG (published) | With the fix |
|---|---|---|
| tree16_v3, R1 / R2 / R3, seeds 3001–3010 | 0/10, 0/10, 0/10 not healthy | **all 30 runs identical to the published ones in every KPI** |
| T_dense_24n R1_light | 4/5 not healthy (seeds 4001–4005) | **0/30** (seeds 4001–4030; 0/5 on 4001–4005) |
| T_dense_24n R3_heavy | 5/5 not healthy | **0/30** (0/5 on 4001–4005) |

With the fix, T_dense_24n healthy medians: latency 0.26 s (R1) and 0.33 s (R3), PDR against the offered load 1.00.

- The v1-rule result of 26 December holds under the v2 rule, now with 30 seeds: the T_dense_24n collapse of Orchestra
  RB is entirely the `rpl_ns` bug.
- The fix does not touch tree16_v3, so the published tree16 ranking and the M2 calibration are unaffected, and the
  Orchestra RB latency offset between Cooja and the 6TiSCH Simulator is not caused by this bug.
- The leaderboard keeps the unmodified Contiki-NG (as stated in v1.5); this file only documents what the fix changes.

## Reproduce

```bash
git -C repos/contiki-ng fetch origin pull/3355/head:pr3355
git -C repos/contiki-ng worktree add --detach ../contiki-fix 0c5e78b9f08f6a022acb09847865619155271bb8
git -C repos/contiki-fix cherry-pick -n 0ed144530
# point repos/contiki-ng of a scratch checkout at contiki-fix (tools/cooja: link the built Cooja), then
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 --submissions orchestra --profiles R1_light R2_mod R3_heavy \
    --seeds 10 --sims cooja --max-cooja 2
# T_dense_24n with the seed list of benchmark/scenarios/generalization/t_dense_24n.json set to 4001-4030
python3 benchmark/harness/run_benchmark.py --scenario t_dense_24n --submissions orchestra --profiles R1_light R3_heavy \
    --seeds 30 --sims cooja --max-cooja 2
```
