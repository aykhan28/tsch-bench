# TSCH Benchmark Leaderboard

_Generated 2026-12-10 13:36 by `benchmark/leaderboard/build_leaderboard.py`. Do not edit by hand._

Cooja/Contiki-NG is the **high-fidelity reference simulator**; ranks use only Cooja results. 6TiSCH Simulator and TSCH-Sim columns show how each scheduler behaves there and how well they agree with Cooja (CSCS).

- Components 1–3 (collapse probability, healthy mode, collapse mode): `[VERIFIED]` definitions from `docs/POC_V4_RESULTS.md` §1; collapse = PDR_net < 0.95 or mean latency > 10 s.
- Ranking rule and CSCS: `[PROPOSED]`.
- **Preliminary:** n = 3 seeds per cell. With 3 seeds, Jeffreys 95% intervals for P_collapse are wide (0/3 → [0, 0.54]).

## Overall

| Scenario | # | Scheduler | Mean rank | Cooja P_collapse (mean over profiles) | CSCS (mean) | Profiles |
|---|---|---|---|---|---|---|
| tree16_v3 | 1 | Orchestra (receiver-based, RPL non-storing rule set) | 1.00 | 0.00 | 0.76 | 2 |
| tree16_v3 | 2 | 6TiSCH Minimal (RFC 8180) | 2.00 | 0.33 | 0.31 | 2 |

## tree16_v3 / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/3 | 0/3 | **0/3** [0.00, 0.54] | 1.000 | 0.32 | 2.76 | — | 0.63 [0.62, 0.64] | 0.91 [0.89, 0.91] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/3 | 0/3 | **0/3** [0.00, 0.54] | 1.000 | 2.75 | 0.99 | — | 0.50 [0.43, 0.55] | 0.67 [0.51, 0.90] |

## tree16_v3 / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/3 | 0/3 | **0/3** [0.00, 0.54] | 1.000 | 0.34 | 2.77 | — | 0.65 [0.64, 0.65] | 0.85 [0.83, 0.87] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/3 | 0/3 | **2/3** [0.18, 0.96] | 1.000 | 0.19 | 13.59 | 0.809 | 0.03 [0.00, 0.14] | 0.02 [0.00, 0.08] |

## Declared adapter deviations

- **Orchestra (receiver-based, RPL non-storing rule set) — 6TiSCH Sim.:** No EB slotframe: EBs and DIOs use the Minimal cell of slotframe 0 (length 31), which plays the default_common role. Receiver hash: MSF SAX hash, slot = 1 + h mod 16, channel = h mod 4 (Contiki: linkaddr hash mod 17). Unicast TX cell to a neighbor is installed on demand while packets are queued (tsch.py:453-491), not on time-source change. Slot priority: slotframe 0 (common) wins over slotframe 1 (unicast) on coincident slots (tsch.py _select_active_cell); Contiki gives the lower handle priority too, but there handle 1 is unicast and handle 2 common.
- **Orchestra (receiver-based, RPL non-storing rule set) — TSCH-Sim:** rpl_ns rule installs TX|SHARED on every unicast slot and picks the receiver's slot per packet (scheduler_orchestra.mjs ns_init/ns_select_packet); Contiki installs TX only at the neighbor's slot.

## Reproduce

```bash
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 --submissions minimal orchestra \
    --profiles R1_light R3_heavy --seeds 3 -P 6
python3 benchmark/leaderboard/build_leaderboard.py
```
