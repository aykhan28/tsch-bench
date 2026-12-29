# TSCH-Sim upstream PR #39: evaluation

Date: 2026-12-29. Branch `tschsim-pr39` (from `tschsim-upstream-pin`). Labels: `[VERIFIED]` computed here,
`[PROPOSED]` a recommendation.

**Result.** Of PR #39's three changes only one moves any result: TSCH-Sim no longer penalises a link's ETX for a
packet dropped before it was transmitted. That is how Contiki-NG and the 6TiSCH Simulator behave, so it is a
correctness fix. Its effect is limited to Minimal (plus a few Orchestra RB runs whose latency moves in the third
decimal): TSCH-Sim's Minimal becomes more robust, which moves it *further* from Cooja and from the 6TiSCH Simulator,
both of which collapse Minimal far more often. No ranking changes; M1 and M2 do not use TSCH-Sim.
**Recommendation `[PROPOSED]`: adopt PR #39 together with the v2 rule**, and report that TSCH-Sim's Minimal is more
robust than in the other two simulators. Keeping the old behaviour because it happens to agree better with Cooja
would pick a simulator version for its agreement with the reference, which the benchmark must not do.

## 1. What PR #39 changes `[VERIFIED]`

PR #39 (merge `2fe2cea`) holds three commits; PR #40 (`166fa6b`, a clear error for a bad configuration path) changes
no result (all 240 published TSCH-Sim runs identical between `2fe2cea` and `166fa6b`).

| Commit | Change | Runs changed alone (240 published runs, on top of `52a55b2`) |
|---|---|---|
| `4cb9efa` Count each lost app packet once | TSCH-Sim's own loss counters (per-source set of lost packets, flushed packets counted, `stats_app_packets_seen` filled) | 0 |
| `5454246` Do not penalize the link when a packet is dropped locally | `packet_sent()` updates ETX and RPL link state only if `num_transmissions > 0` | 28 (12 change state) |
| `b3af9f4` Keep periodic timer handles valid | periodic timers re-inserted as the same object; a periodic timer can remove itself | 0 |

The loss-counter change cannot move our KPIs: they are parsed from TSCH-Sim's log lines (packet generated, app
packet received, tx done, parent switches; `scripts/analyze_poc_v3.py::parse_tschsim`), not from its counters, and the
new log line ("dropping app packet … queue flushed") matches none of the parser's patterns.

## 2. Is the ETX change closer to the other simulators? `[VERIFIED]`

- **Contiki-NG** (`os/net/link-stats.c`, `link_stats_packet_sent`): for `MAC_TX_QUEUE_FULL` it counts a queue drop
  and returns before updating the ETX ("Do not penalize the ETX when the packet is dropped due to a full queue");
  other errors that are not OK/NOACK return without an update too.
- **6TiSCH Simulator** (`SimEngine/Mote/tsch.py`): `rpl.indicate_tx()` (the ETX update) is called only after a
  unicast transmission; a packet dropped because the TX queue is full (`DROPREASON_TXQUEUE_FULL`) never reaches it.
- **TSCH-Sim before PR #39** applied the full no-ACK penalty for every locally dropped packet, so a burst of queue
  drops made a node drop a good parent. After PR #39 it behaves like the other two.

## 3. Effect on all TSCH-Sim cells, 30 seeds `[VERIFIED]`

990 TSCH-Sim runs per version (tree16_v3 5 schedulers × 3 profiles × seeds 3001–3030; the three generalization
topologies × Minimal, Orchestra RB, static reference × 2 profiles × seeds 4001–4030), `52a55b2` against `2fe2cea`,
compared with the 30-seed Cooja runs (branches `seeds-30-critical`, `gen-30-seeds`). Full tables:
`benchmark/case_studies/tschsim_pr39/pr39.md`.

| TSCH-Sim | mean CSCS vs Cooja (33 cells) | mean \|P_TSCH-Sim − P_Cooja\| | median latency ratio TSCH-Sim / Cooja | mean order Spearman vs Cooja |
|---|---|---|---|---|
| `52a55b2` | 0.734 | 0.113 | 0.96 | 0.98 |
| `2fe2cea` (PR #39) | 0.714 | 0.134 | 0.96 | 0.98 |

Not healthy (of 30) in the Minimal cells that change:

| Cell | Cooja | 6TiSCH | TSCH-Sim `52a55b2` | TSCH-Sim PR #39 | CSCS vs Cooja |
|---|---|---|---|---|---|
| tree16_v3 R1_light | 13 | 14 | 1 | 0 | 0.43 → 0.28 |
| tree16_v3 R2_mod | 27 | 25 | 4 | 1 | 0.12 → 0.06 |
| tree16_v3 R3_heavy | 30 | 24 | 18 | 4 | 0.46 → 0.05 |
| T_deep_20n R1_light | 30 | 30 | 5 | 2 | 0.10 → 0.03 |

- The order of the ranked schedulers in TSCH-Sim does not change in any of the 9 scenario–profile pairs (it matches
  Cooja in 8; tree16_v3 R3_heavy swaps Orchestra RB and SB in both versions).
- Agreement of TSCH-Sim with the 6TiSCH Simulator on Minimal falls too (tree16_v3 R3_heavy CSCS 0.29 → 0.11), so the
  move is away from both other simulators, not only from Cooja.
- Reading: the spurious ETX penalty made TSCH-Sim's Minimal collapse for the wrong reason, and that partly hid a
  real difference: TSCH-Sim's shared-cell Minimal is more robust than in Contiki-NG and the 6TiSCH Simulator. The
  cause of that difference is not known yet (shared-cell contention, queue size or backoff model are candidates).
- M1 and M2 take the 6TiSCH Simulator as their source (`benchmark/case_studies/analyze_case_studies.py`,
  `benchmark/scenarios/generalization/analyze_generalization.py`), so PR #39 does not move them. The leaderboard ranks on
  Cooja only, so it does not move either; what changes is the TSCH-Sim CSCS shown for Minimal.

## 4. Prepared for adoption (not merged)

On this branch: TSCH-Sim pinned to `2fe2cea` (README, `docs/VERSIONS.md` §7); the 240 committed TSCH-Sim records
rerun with it (28 change; the changed records carry `"tschsim_commit": "2fe2cea"`) and the five affected
`scores.json` rescored. Published CSCS for TSCH-Sim that change: tree16_v3 Minimal R3_heavy 0.42 → 0.03,
T_deep_20n Minimal R1_light 0.08 → 0.00, R3_heavy 0.70 → 0.66, T_dense_24n Minimal 0.48/0.46 → 0.49/0.48, two
Orchestra RB cells by ≤ 0.004. The site and leaderboard are not rebuilt; the 30-seed files and the v2 refit use the
`52a55b2` runs until this branch is merged with them.

## Reproduce

```bash
git -C repos/tsch-sim checkout 2fe2cea
python3 scripts/run_tschsim_matrix.py --out /tmp/p39                      # and with 52a55b2 into /tmp/pin
python3 scripts/tschsim_pr39_analysis.py --old /tmp/pin --new /tmp/p39 [--abl etx=<dir> ...]
```
