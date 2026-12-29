# TSCH-Sim timer-heap bug: confirmed and fixed upstream

Date: 2026-12-29. Branch `tschsim-upstream-pin` (from `main` 89c9478). Labels: `[VERIFIED]` computed here.

**Result.** The TSCH-Sim maintainer (Atis Elsts) confirmed edi-riga/tsch-sim#37 ("both are valid") and merged the fix
as PR #38, merge commit `52a55b2`. Stock TSCH-Sim at `52a55b2`, with no local patch, reproduces every published
TSCH-Sim run exactly. The benchmark now pins TSCH-Sim to that commit.

## 1. The upstream fix against our patch `[VERIFIED]`

- Between `20890b2` (our earlier pin) and `52a55b2` the only source change is `source/heap.mjs` (commit `b8cacfc`).
- Same algorithm as `patches/tsch-sim-heap-fix.patch`: `heap_remove_at()` moves the last element into the hole and
  sifts it up, then down (before: down only); `heap_extract_min()` pops first and marks the removed element with
  position −1 also when the heap had one element. Upstream factors the sift-up into a `sift_up()` helper.
- The second reported problem, stale `heap_position` of a removed element (removed from a one-element heap or from
  the last position), is fixed in the same commit; its message says so.

Heap tests, both directions:

| Test | stock `20890b2` | our patch | upstream `52a55b2` |
|---|---|---|---|
| ours (`tschsim-heap-test.mjs`: 2000 × 60 inserts and 20 random removals, then the heap property; extracting a sole element) | 1091 violations of 78000; position 0 | 0; −1 | 0; −1 |
| upstream (`tests/heap/check_heap.mjs`) | failed, 28884 errors | passed | passed |

## 2. Rerun of all TSCH-Sim runs `[VERIFIED]`

`scripts/check_tschsim_upstream.py` reruns every TSCH-Sim run with the simulator in `repos/tsch-sim` and compares
its KPIs (PDR, PDR against the offered load, latency, DC, state, formed, participation) with the reference:

- the 240 committed TSCH-Sim records on `main` (tree16_v3 5 schedulers × 3 profiles × 10 seeds, the three
  generalization topologies × 3 schedulers × 2 profiles × 5 seeds): compared exactly;
- 80 further tree16_v3 seeds of the heap-patched 30-seed rescore (`bench_rescored_tschsim_heapfix_30seeds.csv`,
  Minimal and Orchestra RB): compared to 1e-9 relative (the CSV stores rounded text).

| TSCH-Sim | identical runs |
|---|---|
| upstream `52a55b2` (PR #38), no patch | **320 of 320** (240 records, 80 CSV) |
| upstream `166fa6b` (current master: + PR #39, PR #40) | 272 of 320 |

Per-run comparisons: `benchmark/case_studies/tschsim_upstream/compare_upstream_*.json`.

## 3. Later upstream commits (not adopted) `[VERIFIED]`

The same day the maintainer merged PR #39 ("Count each lost app packet once", "Do not penalize the link when a
packet is dropped locally", "Keep periodic timer handles valid after the timer fires") and PR #40 (clear error for a
bad configuration path). With current master (`166fa6b`) 48 of the 320 runs change: Minimal on tree16_v3 (26 runs),
T_dense_24n (10) and T_deep_20n (8), and 4 Orchestra RB runs. 24 runs change state, most of them tree16_v3 Minimal
R3_heavy from collapsed to healthy (15 runs). PR #39 changes how TSCH-Sim treats packets dropped before
transmission (no ETX/RPL penalty), which matters most in Minimal's congested shared cell.

These are modelling changes of TSCH-Sim, not part of the bug we reported, so the benchmark does not adopt them in
this step. Adopting them would change the TSCH-Sim side of the Minimal cells (and so CSCS and the translator inputs
for Minimal); that is a separate decision, best taken together with the v2 refit.

## 4. Changes on this branch

- `README.md` (Setup) and `docs/VERSIONS.md` §6: TSCH-Sim pinned to `52a55b2`, no `git apply`.
- `docs/METRIC_REVISION_V1_5.md` §4: the bug was confirmed and fixed upstream.
- `patches/tsch-sim-heap-fix.patch` stays for the record.
- Not changed: the site and the leaderboard notes (`build_leaderboard.py`, `index.html`, `LEADERBOARD.md`) still name
  the patch; the numbers are the same. At merge their note can read "TSCH-Sim `52a55b2` (upstream fix of #37)".
  `scripts/setup_sims.sh` on branch `reproduce-docker` still applies the patch to `20890b2`; at merge it should
  check out `52a55b2` instead.

## Reproduce

```bash
git clone https://github.com/edi-riga/tsch-sim.git repos/tsch-sim && git -C repos/tsch-sim checkout 52a55b2
python3 scripts/check_tschsim_upstream.py --out /tmp/upstream --csv <bench_rescored_tschsim_heapfix_30seeds.csv> --extra-seeds 30
(cd repos/tsch-sim/tests/heap && node check_heap.mjs heap.json)
```
