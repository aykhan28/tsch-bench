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

## Random permutations `[VERIFIED]`

To see where the published numbering sits among arbitrary ones, 10 random permutations of the node ids 1–16 were
drawn before any run (`make_perm_variants.py`, `random.Random(20261229 + k)`, listed in `results/perms.json`), and the
hash became P(id) (HASH2 = P(a1) + 264·P(a2)). Orchestra RB, SB and link-based, R1_light, seeds 3001–3003:
90 new Cooja runs, 88 healthy (permutation 8 RB seed 3001 collapsed at PDR 0.79; permutation 3 link-based seed 3002
did not form, 7 of 15 joined). Healthy median latency over the 3 seeds:

| Scheduler | published numbering | min / median / max over 10 permutations | published rank (1 = fastest of 11) |
|---|---|---|---|
| Orchestra RB | 0.315 s | 0.208 / 0.246 / 0.299 s | 11 |
| Orchestra SB | 0.268 s | 0.201 / 0.217 / 0.229 s | 11 |
| Orchestra link-based | 0.212 s | 0.199 / 0.234 / 0.253 s | 2 |

- For RB and SB the published numbering is slower than every one of the 10 random numberings; for link-based it is
  among the fastest. The published latencies are therefore not typical of arbitrary addresses.
- Order of the three variants (leaderboard key, PDR at 1%): SB > link-based > RB in 6 of 10, SB > RB > link-based
  in 3, and the published order link-based > SB > RB in 1. SB is faster than link-based in 9 of 10 and than RB in
  10 of 10.
- Healthy median DC is unchanged under every permutation (RB 2.76%, SB and link-based 4.24%).
- Limits: 3 seeds per permutation, one profile, one topology, Cooja only. The 2 unhealthy runs are single events;
  they are counted in the order key (healthy share first) but change no pairwise latency count.

Reproduce:

```bash
python3 benchmark/case_studies/make_perm_variants.py
for k in 0 1 2 3 4 5 6 7 8 9; do for s in rb sb link; do
  python3 benchmark/case_studies/run_cooja_variant.py --submission ${s}_hash_perm$k --profiles R1_light --seeds 3
done; done
python3 benchmark/case_studies/perm_analysis.py      # -> benchmark/case_studies/results/perm.{json,md}
```

## What this means `[PROPOSED]`

- Report Orchestra latencies as a distribution over node numberings: e.g. draw a random permutation of the node ids
  (or of the hash) per seed. A latency difference between Orchestra variants should be claimed only if it holds over
  numberings.
- The same applies to the 6TiSCH Simulator port and to TSCH-Sim: each simulator's address-to-slot mapping has to match
  Contiki-NG's for a cross-simulator comparison of these rules (`M2_SCHEDULER_VARIANCE.md` §3a).
- Not done: the generalization topologies, the R2/R3 profiles over random numberings, the 6TiSCH Simulator and
  TSCH-Sim under the same variants. The leaderboard is unchanged.

## Reproduce

```bash
for v in rb_hash_reversed rb_hash_scrambled sb_hash_reversed sb_hash_scrambled link_hash_reversed link_hash_scrambled; do
  python3 benchmark/case_studies/run_cooja_variant.py --submission $v --seeds 10 --max-cooja 2
done
python3 benchmark/case_studies/numbering_analysis.py      # -> benchmark/case_studies/results/numbering.{json,md}
```
