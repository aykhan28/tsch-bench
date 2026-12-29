# Node numbering decides the Orchestra latencies (and order) in Cooja

Date: 2026-12-29. Branch `m2-scheduler-variance`. Labels: `[VERIFIED]` computed here, `[PROPOSED]` a suggestion.

**Finding.** Orchestra in Contiki-NG places its cells by an address hash whose default is the last byte of the
link-layer address, which in Cooja is the node id (`ORCHESTRA_LINKADDR_HASH`, `orchestra-conf.h`). In tree16_v3 the
ids grow with depth (root 1, its children 2–3, …). For the receiver-based rule a relay therefore waits for a parent
cell that lies *earlier* in the 17-slot slotframe: 11.9 slots per relay hop on average, against 9 for random ids
(`M2_SCHEDULER_VARIANCE.md` §3a). The published latencies, and the published order of the three Orchestra variants,
are partly a property of how the nodes happen to be numbered.

## Test `[VERIFIED]`

Same scenario, firmware, seeds (3001–3010) and Cooja; only the address hash is redefined through `conf_lines`
(variants in `benchmark/case_studies/{rb,sb,link}_hash_{reversed,scrambled}/`, runner `run_cooja_variant.py`):
*reversed* = 255 − id (cell order falls with depth: best case for relaying upwards), *scrambled* = 7 × id (a fixed
permutation of the slots, no order between parent and child). 180 new Cooja runs, all healthy. Healthy median latency:

| Scheduler | default (id) R1 / R2 / R3 | reversed | scrambled |
|---|---|---|---|
| Orchestra RB | 0.32 / 0.34 / 0.35 s | 0.15 / 0.16 / 0.17 s | 0.22 / 0.23 / 0.25 s |
| Orchestra SB | 0.27 / 0.27 / 0.27 s | 0.16 / 0.16 / 0.16 s | 0.22 / 0.22 / 0.22 s |
| Orchestra link-based | 0.21 / 0.21 / 0.21 s | 0.23 / 0.23 / 0.23 s | 0.20 / 0.20 / 0.21 s |

Every change against the default hash is significant (Mann–Whitney p ≤ 0.008). Healthy median DC (2.76–2.77% RB, 4.24–4.25% SB and link-based) and PDR (0.998–1.005) do not change, and every run
is healthy. Order with the leaderboard key (PDR at 1%, `RANK_STABILITY.md`):

| Hash | R1_light | R2_mod / R3_heavy |
|---|---|---|
| default (published numbering) | link-based > SB > RB > Minimal | link-based > SB > RB > Minimal |
| reversed | **RB > SB > link-based** > Minimal | **SB > RB > link-based** > Minimal |
| scrambled | link-based > SB > RB > Minimal | link-based > SB > RB > Minimal |

- Halving or doubling Orchestra RB's latency takes nothing but renumbering the nodes. RB and SB depend on the order of
  parent and child cells; link-based hashes the pair and is nearly insensitive (±10%).
- With the reversed numbering the order of the three Orchestra variants is inverted. With the scrambled one it is the
  published order, but RB and SB are only 0.002–0.03 s apart.
- Minimal and the static reference do not use the hash. Minimal stays last under every numbering.
- Real deployments have arbitrary addresses, so neither the published numbering nor the reversed one is "the" result.

## What this means `[PROPOSED]`

- Report Orchestra latencies as a distribution over node numberings: e.g. draw a random permutation of the node ids
  (or of the hash) per seed. A latency difference between Orchestra variants should be claimed only if it holds over
  numberings.
- The same applies to the 6TiSCH Simulator port and to TSCH-Sim: each simulator's address-to-slot mapping has to match
  Contiki-NG's for a cross-simulator comparison of these rules (`M2_SCHEDULER_VARIANCE.md` §3a).
- Not done: random permutations per seed, the generalization topologies, the 6TiSCH Simulator and TSCH-Sim under the
  same variants. The leaderboard is unchanged.

## Reproduce

```bash
for v in rb_hash_reversed rb_hash_scrambled sb_hash_reversed sb_hash_scrambled link_hash_reversed link_hash_scrambled; do
  python3 benchmark/case_studies/run_cooja_variant.py --submission $v --seeds 10 --max-cooja 2
done
python3 benchmark/case_studies/numbering_analysis.py      # -> benchmark/case_studies/results/numbering.{json,md}
```
