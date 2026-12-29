# Orchestra latency as a distribution over node numberings (paper material)

Date: 2026-12-29. Branch `numbering-distribution` (from `m2-scheduler-variance`). Labels: `[VERIFIED]` computed here,
`[PROPOSED]` a suggestion. Background: `NODE_NUMBERING.md`.

**Status.** Complete: 20 random numberings × 3 Orchestra variants × R1–R3 × 3 seeds = 540 new Cooja runs (0 failed).
Detailed tables: `benchmark/case_studies/results/perm.md`.

## Method `[VERIFIED]`

Contiki-NG's Orchestra places unicast cells by `ORCHESTRA_LINKADDR_HASH`, by default the last address byte, which is
the Cooja node id. 20 random permutations P_k of the ids 1–16 of tree16_v3 were drawn before any run
(`make_perm_variants.py`, `random.Random(20261229 + k)`, `results/perms.json`), and the hash was replaced by P_k(id)
(link-based: P_k(a1) + 264·P_k(a2)). Each numbering: Orchestra RB, SB and link-based, seeds 3001–3003, Cooja,
same firmware and scenario as the published runs. Per numbering the healthy median over the 3 seeds is one point.

## Results `[VERIFIED]`

Healthy median latency, published numbering against the 20 random numberings (median [p10, p90]); the last column
counts the random numberings that are faster than the published one.

| Profile | Orchestra RB | Orchestra SB | Orchestra link-based |
|---|---|---|---|
| R1_light | 0.315 vs 0.237 [0.194, 0.278] s, 20/20 | 0.268 vs 0.212 [0.200, 0.224] s, 20/20 | 0.212 vs 0.233 [0.211, 0.253] s, 2/20 |
| R2_mod | 0.347 vs 0.241 [0.204, 0.294] s, 20/20 | 0.269 vs 0.214 [0.199, 0.226] s, 20/20 | 0.209 vs 0.234 [0.208, 0.255] s, 2/20 |
| R3_heavy | 0.338 vs 0.265 [0.218, 0.305] s, 20/20 | 0.269 vs 0.212 [0.203, 0.225] s, 20/20 | 0.214 vs 0.236 [0.219, 0.260] s, 2/20 |

![fig10](figures/fig10_node_numbering.png)

- In every profile the published numbering (ids grow with depth) is slower than all 20 random numberings for RB and
  SB, and faster than 18 of 20 for link-based. Published / median over numberings: RB 1.27–1.44, SB 1.26–1.27,
  link-based 0.89–0.91.
- DC does not depend on the numbering (RB 2.76–2.77%, SB and link-based 4.23–4.25% under every numbering): the same
  cells are used, in other slots. PDR in healthy runs stays at 1.00.
- Order of the three variants with the leaderboard key (PDR at 1%), counted over the 20 numberings:

| Profile | published order | SB first | most frequent order | published order occurs |
|---|---|---|---|---|
| R1_light | link-based > SB > RB | 15 | SB > link-based > RB (10) | 2 |
| R2_mod | SB > RB > link-based | 13 | SB > link-based > RB (7) | 6 |
| R3_heavy | link-based > SB > RB | 15 | SB > link-based > RB (12) | 2 |

  Pairwise latency, faster in how many of 20: SB vs RB 17/17/19, SB vs link-based 18/17/18, link-based vs RB
  14/14/15 (R1/R2/R3).
- Health: 11 of the 540 runs are not healthy (5 SB, 5 link-based, 1 RB; 7 not formed, 4 collapsed), against 0 of 270
  for the published numbering over seeds 3001–3030 (Fisher p = 0.02). They fall in 6 of the 20 numberings, never more than one
  per numbering, scheduler and profile. The cause was not investigated; it is a second, smaller way in which the
  published numbering is not typical.

**Mechanism.** A slot belongs to hash mod 17. An RB relay receives in its own cell and forwards in its parent's, so it
waits (h(parent) − h(relay)) mod 17 slots; an SB relay waits (h(relay) − h(child)) mod 17. With candidate parents
taken from the topology (equal weight, no fitting; `numbering_wait_model.py`) this model ranks the 23 numberings
(20 random + published + reversed + scrambled) like the measured latency in every profile: Spearman 0.93–0.95 for RB
and 0.95–0.99 for SB, R² 0.91–0.99, slope 0.013–0.015 s per slot (one 10 ms slot plus queueing, about 1.3 relay hops
per packet). The published numbering gives the largest model wait for both rules (14.6 and 12.3 slots per relay hop,
against 7–10 for most random numberings). The model's parent sets are an approximation; it checks the mechanism and
is not used anywhere else.

## How the leaderboard would read `[PROPOSED]`

- Report each Orchestra variant's latency as the median and p10–p90 over random numberings instead of the single
  published value (e.g. R1: RB 0.24 [0.19, 0.28] s, SB 0.21 [0.20, 0.22] s, link-based 0.23 [0.21, 0.25] s).
- Rank by the median over numberings, and call two schedulers tied unless one is faster in at least 17 of 20
  numberings (two-sided sign test p = 0.003). Then in every profile SB is first; RB and link-based are tied
  (link-based faster in 14–15 of 20, medians 0.004–0.03 s apart). The published orders are not supported.
- Unaffected: DC, PDR, the collapse verdicts of the published runs, 6TiSCH Minimal (no address hash; still last) and
  the static control reference.
- The 17-of-20 threshold is a suggestion fixed here, not tuned on these results. The site and leaderboard are
  unchanged on this branch.

## Text for the paper (draft) `[PROPOSED]`

> Orchestra derives its unicast cells from a hash of the node address, which Contiki-NG takes as the last address
> byte, i.e. the node id in Cooja. In tree16 the ids grow with depth, so a relay's next cell tends to lie early in the
> slotframe. Over 20 random node numberings the median latency of the receiver-based rule is 0.24–0.27 s
> (p10–p90 0.19–0.31 s across profiles) against 0.32–0.35 s for the published numbering, which is slower than every
> random one; the sender-based rule behaves the same way (0.21 s against 0.27 s), while the link-based rule is
> nearly insensitive. A parameter-free model of the per-hop wait ranks the numberings like the measured latencies
> (Spearman 0.93–0.99). Duty cycle and PDR are unaffected. We therefore report Orchestra latencies as distributions
> over numberings; under this reporting the sender-based rule is fastest in every traffic profile, and the
> receiver-based and link-based rules are not distinguishable. Address-to-cell mappings must also match across
> simulators: the 6TiSCH Simulator port of the receiver-based rule used a different hash, which accounts for its
> 1.6× latency gap to Cooja.

## Not covered

- Cooja only. The 6TiSCH Simulator and TSCH-Sim ports were not run over numberings.
- One topology (tree16_v3); the generalization topologies were not run over numberings.
- 3 seeds per numbering. In R1 the median seed range within a numbering (RB 0.017 s, SB 0.006 s, link-based
  0.011 s) is about a quarter of the p10–p90 spread between numberings (0.084, 0.024, 0.042 s), so per-numbering
  medians still carry some seed noise.

## Reproduce

```bash
python3 benchmark/case_studies/make_perm_variants.py --n 20
for pr in R1_light R2_mod R3_heavy; do for k in $(seq 0 19); do for s in rb sb link; do
  python3 benchmark/case_studies/run_cooja_variant.py --submission ${s}_hash_perm$k --profiles $pr --seeds 3
done; done; done
python3 benchmark/case_studies/numbering_wait_model.py
python3 benchmark/case_studies/perm_analysis.py     # -> results/perm.{json,md}, docs/figures/fig10_node_numbering.png
```
