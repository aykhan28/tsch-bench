# Orchestra latency as a distribution over node numberings (paper material)

Date: 2026-12-29. Branch `numbering-distribution` (from `m2-scheduler-variance`). Labels: `[VERIFIED]` computed here,
`[PROPOSED]` a suggestion, `[PENDING]` still running. Background: `NODE_NUMBERING.md`.

**Status.** R1_light is complete (20 numberings). R2_mod and R3_heavy are running; their sections are filled in by
`perm_analysis.py` (`benchmark/case_studies/results/perm.md`) as the runs finish.

## Method `[VERIFIED]`

Contiki-NG's Orchestra places unicast cells by `ORCHESTRA_LINKADDR_HASH`, by default the last address byte, which is
the Cooja node id. 20 random permutations P_k of the ids 1–16 of tree16_v3 were drawn before any run
(`make_perm_variants.py`, `random.Random(20261229 + k)`, `results/perms.json`), and the hash was replaced by P_k(id)
(link-based: P_k(a1) + 264·P_k(a2)). Each numbering: Orchestra RB, SB and link-based, seeds 3001–3003, Cooja,
same firmware and scenario as the published runs. Per numbering the healthy median over the 3 seeds is one point.

## R1_light `[VERIFIED]`

180 runs; 177 healthy (one RB run collapsed at PDR 0.79, two link-based runs did not form).

| Scheduler | published numbering | median [p10, p90] over 20 numberings | numberings faster than published | DC |
|---|---|---|---|---|
| Orchestra RB | 0.315 s | 0.237 [0.194, 0.278] s | 20 of 20 | 2.76%, unchanged |
| Orchestra SB | 0.268 s | 0.212 [0.200, 0.224] s | 20 of 20 | 4.24%, unchanged |
| Orchestra link-based | 0.212 s | 0.233 [0.211, 0.253] s | 2 of 20 | 4.24%, unchanged |

![fig10](figures/fig10_node_numbering.png)

- The published numbering (ids grow with depth) is the slowest of all 21 for RB and SB, and one of the fastest for
  link-based. The published RB latency is 1.33× the median over numberings, SB 1.26×, link-based 0.91×.
- DC does not depend on the numbering at all (same cells, other slots). PDR stays at 1.00 in healthy runs.
- Order of the three variants with the leaderboard key (PDR at 1%): SB > link-based > RB in 10 of 20,
  SB > RB > link-based in 5, link-based > SB > RB (the published order) in 2, RB first in 3. SB is faster than RB in
  17 of 20 and than link-based in 18 of 20; link-based is faster than RB in 14 of 20.

**Mechanism.** A slot belongs to hash mod 17. An RB relay receives in its own cell and forwards in its parent's, so it
waits (h(parent) − h(relay)) mod 17 slots; an SB relay waits (h(relay) − h(child)) mod 17. With candidate parents
taken from the topology (equal weight, no fitting; `numbering_wait_model.py`) this model ranks the 23 numberings
(20 random + published + reversed + scrambled) almost exactly as the measured latency: Spearman 0.95 for RB and SB,
R² 0.93 and 0.98, slope 0.013–0.014 s per slot (one 10 ms slot plus queueing, about 1.3 relay hops per packet on
average). The published numbering gives the largest model wait for both (14.6 and 12.3 slots per relay hop, against
7–10 for most random numberings). The model's parent sets are an approximation; it is a check of the mechanism,
not a predictor used anywhere else.

## How the leaderboard would read `[PROPOSED]`

- Report each Orchestra variant's latency as the median and p10–p90 over random numberings (R1: RB 0.24 [0.19, 0.28] s,
  SB 0.21 [0.20, 0.22] s, link-based 0.23 [0.21, 0.25] s) instead of the single published value.
- Rank by the median over numberings, and call two schedulers tied when one is faster in fewer than, say, 15 of 20
  numberings. R1: SB first (faster than both in ≥ 17 of 20); RB and link-based tied (14 of 20, medians 0.004 s apart).
  The published order link-based > SB > RB is not supported.
- Unaffected: DC, PDR, the collapse verdicts of the published runs, 6TiSCH Minimal (no address hash; still last) and
  the static control reference.
- The site and leaderboard are unchanged on this branch.

## Text for the paper (draft) `[PROPOSED]`

> Orchestra derives its unicast cells from a hash of the node address, which Contiki-NG takes as the last address
> byte, i.e. the node id in Cooja. In tree16 the ids grow with depth, so a relay's next cell lies early in the
> slotframe and the receiver-based rule waits 14.6 of 17 slots per relay hop on average. Over 20 random node
> numberings the median latency of Orchestra RB is 0.24 s (p10–p90: 0.19–0.28 s) against 0.32 s for the published
> numbering, and every random numbering is faster; the same holds for the sender-based rule (0.21 s against 0.27 s),
> while the link-based rule is nearly insensitive. A parameter-free wait model ranks the numberings like the measured
> latencies (Spearman 0.95). Duty cycle and PDR are unaffected. We therefore report Orchestra latencies as
> distributions over numberings; under this reporting the sender-based rule is fastest, and the receiver-based and
> link-based rules are not distinguishable. Address-to-cell mappings must also match across simulators: the 6TiSCH
> Simulator port of the receiver-based rule used a different hash, which accounts for its 1.6× latency gap to Cooja.

## Not covered

- Cooja only. The 6TiSCH Simulator and TSCH-Sim ports were not run over numberings.
- One topology (tree16_v3); the generalization topologies were not run over numberings.
- 3 seeds per numbering. In R1 the median seed range within a numbering (RB 0.017 s, SB 0.006 s, link-based
  0.011 s) is about a quarter of the p10–p90 spread between numberings (0.084, 0.024, 0.042 s), so per-numbering
  medians still carry some seed noise.
- R2_mod and R3_heavy `[PENDING]`.

## Reproduce

```bash
python3 benchmark/case_studies/make_perm_variants.py --n 20
for pr in R1_light R2_mod R3_heavy; do for k in $(seq 0 19); do for s in rb sb link; do
  python3 benchmark/case_studies/run_cooja_variant.py --submission ${s}_hash_perm$k --profiles $pr --seeds 3
done; done; done
python3 benchmark/case_studies/numbering_wait_model.py
python3 benchmark/case_studies/perm_analysis.py     # -> results/perm.{json,md}, docs/figures/fig10_node_numbering.png
```
