# TSCH Benchmark Leaderboard

_Generated 2026-12-12 08:23 by `benchmark/leaderboard/build_leaderboard.py`. Do not edit by hand._

Cooja/Contiki-NG is the **high-fidelity reference simulator**; ranks use only Cooja results. 6TiSCH Simulator and TSCH-Sim columns show how each scheduler behaves there and how well they agree with Cooja (CSCS).

- Components 1–3 (collapse probability, healthy mode, collapse mode): `[VERIFIED]` definitions from `docs/POC_V4_RESULTS.md` §1; collapse = PDR_net < 0.95 or mean latency > 10 s.
- Ranking rule and CSCS: `[PROPOSED]`.
- **Preliminary:** n = 5/10 seeds per cell. With 3 seeds, Jeffreys 95% intervals for P_collapse are wide (0/3 → [0, 0.54]).

## Overall

| Scenario | # | Scheduler | Mean rank | Cooja P_collapse (mean over profiles) | CSCS (mean) | Profiles |
|---|---|---|---|---|---|---|
| t_deep_20n | 1 | Dedicated static (centralized, collision-free) | 1.00 | 0.00 | 0.79 | 2 |
| t_deep_20n | 2 | Orchestra (receiver-based, RPL non-storing rule set) | 2.00 | 0.00 | 0.74 | 2 |
| t_deep_20n | 3 | 6TiSCH Minimal (RFC 8180) | 3.00 | 0.80 | 0.26 | 2 |
| t_dense_24n | 4 | Dedicated static (centralized, collision-free) | 1.00 | 0.00 | 0.81 | 2 |
| t_dense_24n | 5 | 6TiSCH Minimal (RFC 8180) | 2.00 | 1.00 | 0.52 | 2 |
| t_dense_24n | 6 | Orchestra (receiver-based, RPL non-storing rule set) | 2.00 | 1.00 | 0.00 | 2 |
| t_small_10n | 7 | Dedicated static (centralized, collision-free) | 1.00 | 0.00 | 0.80 | 2 |
| t_small_10n | 8 | Orchestra (receiver-based, RPL non-storing rule set) | 2.00 | 0.00 | 0.76 | 2 |
| t_small_10n | 9 | 6TiSCH Minimal (RFC 8180) | 3.00 | 0.00 | 0.72 | 2 |
| tree16_v3 | 10 | Dedicated static (centralized, collision-free) | 1.00 | 0.00 | 0.81 | 3 |
| tree16_v3 | 11 | Orchestra link-based (ALICE-inspired, RPL storing) | 2.00 | 0.00 | 0.74 | 3 |
| tree16_v3 | 12 | Orchestra SB (sender-based, RPL storing rule) | 3.00 | 0.00 | 0.74 | 3 |
| tree16_v3 | 13 | Orchestra (receiver-based, RPL non-storing rule set) | 4.00 | 0.00 | 0.75 | 3 |
| tree16_v3 | 14 | 6TiSCH Minimal (RFC 8180) | 5.00 | 0.53 | 0.16 | 3 |

## t_deep_20n / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.14 | 4.72 | — | 0.69 [0.69, 0.69] | 0.90 [0.89, 0.90] |
| 2 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.50 | 2.76 | — | 0.65 [0.65, 0.66] | 0.87 [0.85, 0.89] |
| 3 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/5 | 0/5 | **3/5** [0.21, 0.91] | 0.971 | 5.65 | 2.10 | 0.636 | 0.07 [0.00, 0.28] | 0.10 [0.00, 0.38] |

## t_deep_20n / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.14 | 4.73 | — | 0.70 [0.69, 0.70] | 0.86 [0.85, 0.87] |
| 2 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.53 | 2.78 | — | 0.66 [0.65, 0.66] | 0.79 [0.77, 0.81] |
| 3 | 6TiSCH Minimal (RFC 8180) | native / native / native | 4/5 | 5/5 | **5/5** [0.62, 1.00] | — | — | — | 0.842 | 0.35 [0.18, 0.44] | 0.51 [0.42, 0.62] |

## t_dense_24n / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.15 | 2.87 | — | 0.73 [0.72, 0.74] | 0.89 [0.88, 0.90] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 5/5 | 5/5 | **5/5** [0.62, 1.00] | — | — | — | 0.803 | 0.47 [0.41, 0.49] | 0.62 [0.51, 0.73] |
| 2 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **5/5** [0.62, 1.00] | — | — | — | 0.822 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |

## t_dense_24n / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.16 | 2.88 | — | 0.74 [0.74, 0.74] | 0.86 [0.86, 0.87] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 5/5 | 5/5 | **5/5** [0.62, 1.00] | — | — | — | 0.783 | 0.46 [0.42, 0.48] | 0.54 [0.48, 0.63] |
| 2 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **5/5** [0.62, 1.00] | — | — | — | 0.852 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |

## t_small_10n / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.15 | 2.96 | — | 0.73 [0.72, 0.73] | 0.89 [0.87, 0.91] |
| 2 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.23 | 2.75 | — | 0.64 [0.62, 0.65] | 0.91 [0.90, 0.91] |
| 3 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.88 | 1.00 | — | 0.65 [0.61, 0.70] | 0.90 [0.87, 0.91] |

## t_small_10n / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.15 | 2.97 | — | 0.73 [0.73, 0.73] | 0.87 [0.87, 0.88] |
| 2 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.24 | 2.76 | — | 0.66 [0.64, 0.67] | 0.85 [0.81, 0.88] |
| 3 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 1.54 | 0.99 | — | 0.48 [0.38, 0.64] | 0.86 [0.82, 0.87] |

## tree16_v3 / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.15 | 3.49 | — | 0.73 [0.72, 0.73] | 0.90 [0.89, 0.90] |
| 2 | Orchestra link-based (ALICE-inspired, RPL storing) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.21 | 4.24 | — | 0.65 [0.64, 0.65] | 0.86 [0.85, 0.86] |
| 3 | Orchestra SB (sender-based, RPL storing rule) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.27 | 4.24 | — | 0.65 [0.64, 0.65] | 0.86 [0.85, 0.86] |
| 4 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.32 | 2.76 | — | 0.63 [0.63, 0.64] | 0.88 [0.85, 0.89] |
| 5 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/10 | 0/10 | **2/10** [0.04, 0.50] | 1.000 | 1.93 | 0.99 | 0.742 | 0.30 [0.15, 0.47] | 0.47 [0.24, 0.72] |

## tree16_v3 / R2_mod

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.15 | 3.50 | — | 0.73 [0.73, 0.73] | 0.88 [0.88, 0.89] |
| 2 | Orchestra link-based (ALICE-inspired, RPL storing) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.21 | 4.25 | — | 0.64 [0.64, 0.65] | 0.83 [0.81, 0.85] |
| 3 | Orchestra SB (sender-based, RPL storing rule) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.27 | 4.25 | — | 0.65 [0.64, 0.65] | 0.84 [0.84, 0.85] |
| 4 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.34 | 2.76 | — | 0.65 [0.64, 0.67] | 0.84 [0.83, 0.85] |
| 5 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/10 | 0/10 | **6/10** [0.30, 0.85] | 0.999 | 2.45 | 5.92 | 0.897 | 0.08 [0.01, 0.21] | 0.10 [0.01, 0.29] |

## tree16_v3 / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR_net | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR_net | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dedicated static (centralized, collision-free) | port / port / port | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.14 | 3.50 | — | 0.73 [0.73, 0.73] | 0.87 [0.86, 0.87] |
| 2 | Orchestra link-based (ALICE-inspired, RPL storing) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.21 | 4.25 | — | 0.65 [0.65, 0.65] | 0.82 [0.82, 0.82] |
| 3 | Orchestra SB (sender-based, RPL storing rule) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.27 | 4.25 | — | 0.65 [0.65, 0.65] | 0.82 [0.81, 0.82] |
| 4 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.35 | 2.77 | — | 0.64 [0.64, 0.65] | 0.83 [0.82, 0.84] |
| 5 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/10 | 0/10 | **8/10** [0.50, 0.96] | 0.993 | 1.36 | 18.95 | 0.848 | 0.01 [0.00, 0.06] | 0.01 [0.00, 0.06] |

## Component details (all simulators)

Healthy mode: median [IQR]. Collapse mode: median [min–max]. DC in %; latency in s; control in packets/node/min.

### t_deep_20n / R1_light

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 3.65 [3.65–3.65] | 25.3 [25.1–25.5] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.13 [0.13–0.13] | 3.51 [3.51–3.51] | 4.3 [4.3–4.3] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 4.72 [4.72–4.72] | 4.5 [4.5–4.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.41 [0.41–0.41] | 2.13 [2.13–2.13] | 23.9 [23.9–24.0] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [0.997–1.000] | 0.50 [0.50–0.51] | 2.06 [2.06–2.06] | 4.0 [4.0–4.1] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.50 [0.50–0.52] | 2.76 [2.76–2.76] | 4.5 [4.5–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.979 [0.961–0.987] | 5.08 [4.25–6.26] | 9.63 [9.34–15.21] | 20.1 [19.8–21.0] | — | — |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 3.63 [3.28–3.79] | 0.80 [0.80–0.80] | 3.8 [3.8–3.9] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 3/5 = 0.60 [0.21, 0.91] | 0.971 [0.964–0.979] | 5.65 [4.51–6.78] | 2.10 [1.55–2.65] | 5.4 [5.1–5.8] | 0.636 [0.571–0.744] | 23.8 [17.5–43.8] |

### t_deep_20n / R3_heavy

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 3.67 [3.67–3.67] | 25.2 [25.1–25.5] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.13 [0.13–0.13] | 3.53 [3.53–3.54] | 4.1 [4.1–4.1] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 4.73 [4.73–4.73] | 4.5 [4.5–4.6] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.43 [0.43–0.44] | 2.16 [2.16–2.16] | 23.6 [23.4–23.8] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.996 [0.995–0.996] | 0.53 [0.53–0.54] | 2.09 [2.08–2.09] | 3.8 [3.7–3.9] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.53 [0.52–0.54] | 2.78 [2.78–2.78] | 4.5 [4.5–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 4/5 = 0.80 [0.37, 0.98] | 0.955 [0.955–0.955] | 8.26 [8.26–8.26] | 23.65 [23.65–23.65] | 17.3 [17.3–17.3] | 0.942 [0.938–0.961] | 9.0 [5.5–13.7] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.916 [0.837–0.949] | 14.5 [10.3–15.5] |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.842 [0.700–0.889] | 25.6 [17.4–42.4] |

### t_dense_24n / R1_light

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.15 [0.15–0.15] | 2.31 [2.31–2.31] | 26.0 [25.8–26.0] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 2.17 [2.17–2.17] | 4.4 [4.4–4.4] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.15 [0.15–0.15] | 2.87 [2.87–2.87] | 4.6 [4.6–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.861 [0.676–0.877] | 4.3 [3.6–5.1] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.518 [0.292–0.814] | 29.8 [11.1–42.2] |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.803 [0.781–0.886] | 16.7 [8.2–18.4] |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.995 [0.995–1.000] | 0.38 [0.38–0.41] | 2.18 [2.17–2.24] | 24.4 [24.3–24.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.995 [0.988–0.995] | 0.26 [0.26–0.27] | 2.05 [2.05–2.06] | 4.3 [4.3–4.3] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.822 [0.680–0.924] | 0.2 [0.2–0.3] |

### t_dense_24n / R3_heavy

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.15 [0.15–0.15] | 2.32 [2.32–2.32] | 25.9 [25.9–26.2] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 2.18 [2.18–2.18] | 4.2 [4.2–4.2] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.16 [0.15–0.16] | 2.88 [2.88–2.88] | 4.6 [4.6–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.804 [0.756–0.839] | 6.3 [4.4–8.8] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.418 [0.352–0.639] | 44.8 [26.9–51.8] |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.783 [0.726–0.840] | 22.3 [18.9–30.6] |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.998 [0.997–0.999] | 0.46 [0.44–0.49] | 2.21 [2.18–2.93] | 24.3 [24.3–24.3] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.974 [0.966–0.976] | 0.34 [0.31–0.39] | 2.08 [2.07–2.10] | 4.0 [4.0–4.1] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.852 [0.758–0.893] | 0.3 [0.3–0.3] |

### t_small_10n / R1_light

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.15] | 2.34 [2.34–2.34] | 29.7 [29.7–29.8] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.13–0.14] | 2.21 [2.21–2.21] | 4.4 [4.3–4.4] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.15 [0.14–0.15] | 2.96 [2.96–2.96] | 4.5 [4.5–4.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.16] | 2.11 [2.11–2.11] | 28.2 [28.0–28.4] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.24 [0.24–0.24] | 2.05 [2.05–2.05] | 4.4 [4.3–4.4] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.23 [0.22–0.24] | 2.75 [2.75–2.75] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [0.994–1.000] | 1.42 [1.03–1.47] | 0.90 [0.90–0.91] | 28.5 [28.5–29.0] | — | — |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.94 [0.83–0.99] | 0.78 [0.78–0.78] | 4.3 [4.3–4.3] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.88 [0.71–0.91] | 1.00 [1.00–1.00] | 4.5 [4.5–4.5] | — | — |

### t_small_10n / R3_heavy

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.15] | 2.35 [2.35–2.36] | 29.5 [29.4–30.1] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 2.22 [2.22–2.22] | 4.2 [4.2–4.2] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.15 [0.15–0.15] | 2.97 [2.97–2.97] | 4.5 [4.5–4.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.17 [0.16–0.17] | 2.12 [2.12–2.12] | 28.0 [27.7–28.1] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [0.997–1.000] | 0.25 [0.24–0.25] | 2.06 [2.06–2.06] | 4.2 [4.2–4.2] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.24 [0.24–0.25] | 2.76 [2.76–2.76] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.983 [0.980–0.997] | 1.56 [1.44–1.96] | 1.06 [0.92–10.92] | 27.8 [24.7–28.1] | — | — |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 1.39 [1.28–1.51] | 0.79 [0.79–0.79] | 4.0 [4.0–4.1] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 1.54 [1.22–2.14] | 0.99 [0.99–0.99] | 4.5 [4.5–4.5] | — | — |

### tree16_v3 / R1_light

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.15 [0.14–0.15] | 2.74 [2.74–2.74] | 28.5 [28.4–28.6] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.13 [0.13–0.14] | 2.61 [2.61–2.61] | 4.4 [4.3–4.4] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.15 [0.14–0.15] | 3.49 [3.49–3.49] | 4.5 [4.5–4.5] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.22 [0.22–0.23] | 1.94 [1.94–1.94] | 27.0 [26.8–27.2] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.20 [0.20–0.20] | 3.13 [3.13–3.13] | 4.3 [4.2–4.3] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.21 [0.21–0.21] | 4.24 [4.24–4.24] | 5.5 [5.5–5.5] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.28 [0.28–0.28] | 1.94 [1.94–1.95] | 26.7 [26.6–26.9] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.26 [0.25–0.26] | 3.14 [3.14–3.14] | 4.3 [4.2–4.3] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.27 [0.27–0.27] | 4.24 [4.24–4.24] | 5.5 [5.5–5.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.19 [0.19–0.21] | 2.12 [2.12–2.12] | 26.8 [26.7–27.0] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.991–1.000] | 0.32 [0.32–0.33] | 2.05 [2.05–2.05] | 4.2 [4.2–4.2] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.32 [0.31–0.33] | 2.76 [2.76–2.76] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.989 [0.985–0.995] | 2.28 [2.09–2.50] | 11.48 [8.02–14.10] | 24.1 [23.0–24.7] | — | — |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 1.91 [1.82–2.44] | 0.79 [0.79–0.79] | 4.1 [4.1–4.1] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 10 | 2/10 = 0.20 [0.04, 0.50] | 1.000 [1.000–1.000] | 1.93 [1.75–2.75] | 0.99 [0.99–2.58] | 4.6 [4.5–5.0] | 0.742 [0.729–0.756] | 32.2 [22.4–42.0] |

### tree16_v3 / R2_mod

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 2.75 [2.75–2.75] | 28.3 [28.1–28.5] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.13 [0.13–0.14] | 2.61 [2.61–2.61] | 4.3 [4.2–4.3] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.15 [0.14–0.15] | 3.50 [3.50–3.50] | 4.5 [4.5–4.5] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.22 [0.22–0.23] | 1.95 [1.95–1.95] | 26.9 [26.6–27.0] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.20 [0.20–0.20] | 3.14 [3.14–3.14] | 4.2 [4.2–4.2] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.21 [0.21–0.21] | 4.25 [4.24–4.25] | 5.5 [5.4–5.5] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.28 [0.28–0.28] | 1.95 [1.95–1.95] | 27.0 [26.8–27.1] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.26 [0.26–0.26] | 3.15 [3.15–3.15] | 4.1 [4.1–4.1] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.27 [0.27–0.27] | 4.25 [4.25–4.25] | 5.5 [5.5–5.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.22 [0.20–0.24] | 2.13 [2.13–2.13] | 27.0 [26.6–27.2] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.995 [0.995–0.997] | 0.33 [0.33–0.34] | 2.06 [2.06–2.06] | 4.1 [4.1–4.2] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.34 [0.33–0.35] | 2.76 [2.76–2.76] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.983 [0.977–0.985] | 2.72 [2.44–2.92] | 11.71 [8.34–14.49] | 22.8 [22.3–23.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 2.91 [2.66–3.13] | 0.80 [0.80–0.80] | 3.9 [3.9–4.0] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 10 | 6/10 = 0.60 [0.30, 0.85] | 0.999 [0.995–1.000] | 2.45 [2.06–2.80] | 5.92 [2.71–9.35] | 4.9 [4.3–5.5] | 0.897 [0.759–0.951] | 13.8 [5.3–19.2] |

### tree16_v3 / R3_heavy

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR_net | Healthy latency | Healthy DC | Healthy control | Collapse PDR_net | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Dedicated static (centralized, collision-free) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.15 [0.14–0.15] | 2.76 [2.76–2.76] | 28.4 [28.3–28.6] | — | — |
| Dedicated static (centralized, collision-free) | TSCH-Sim | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 2.62 [2.62–2.62] | 4.1 [4.1–4.2] | — | — |
| Dedicated static (centralized, collision-free) | Cooja (ref.) | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.14 [0.14–0.15] | 3.50 [3.50–3.50] | 4.5 [4.5–4.5] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.23 [0.22–0.23] | 1.96 [1.96–1.96] | 26.9 [26.7–27.0] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.20 [0.20–0.20] | 3.15 [3.15–3.15] | 4.1 [4.1–4.1] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.21 [0.21–0.22] | 4.25 [4.25–4.25] | 5.5 [5.5–5.5] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.28 [0.28–0.28] | 1.96 [1.96–1.96] | 26.9 [26.8–27.0] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.26 [0.26–0.26] | 3.15 [3.15–3.15] | 4.0 [4.0–4.1] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.27 [0.27–0.27] | 4.25 [4.25–4.25] | 5.5 [5.5–5.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.23 [0.22–0.23] | 2.14 [2.14–2.14] | 26.8 [26.7–26.9] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.997 [0.996–0.999] | 0.34 [0.33–0.35] | 2.07 [2.07–2.07] | 4.0 [3.9–4.1] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.35 [0.34–0.36] | 2.77 [2.77–2.77] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.978 [0.974–0.981] | 3.53 [2.97–3.70] | 11.62 [9.43–14.97] | 22.4 [21.6–23.1] | — | — |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.999 [0.998–1.000] | 3.61 [2.89–4.12] | 0.81 [0.81–0.81] | 3.8 [3.7–3.9] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 10 | 8/10 = 0.80 [0.50, 0.96] | 0.993 [0.989–0.996] | 1.36 [0.78–1.94] | 18.95 [16.27–21.63] | 6.1 [5.5–6.6] | 0.848 [0.635–0.882] | 21.9 [12.8–36.6] |


## Declared adapter deviations

- **Dedicated static (centralized, collision-free) — 6TiSCH Sim.:** Slotframe 0 Minimal cell wins over a dedicated cell on coincident slots (slot 0 is never used by dedicated cells, so this never happens).
- **Dedicated static (centralized, collision-free) — Cooja (ref.):** Shared cell is Orchestra default_common (slot 0, channel offset 0, link type ADVERTISING because EBSF_PERIOD = 0) instead of tsch_schedule_create_minimal; equivalent single shared cell.
- **Orchestra (receiver-based, RPL non-storing rule set) — 6TiSCH Sim.:** No EB slotframe: EBs and DIOs use the Minimal cell of slotframe 0 (length 31), which plays the default_common role. Receiver hash: MSF SAX hash, slot = 1 + h mod 16, channel = h mod 4 (Contiki: linkaddr hash mod 17). Unicast TX cell to a neighbor is installed on demand while packets are queued (tsch.py:453-491), not on time-source change. Slot priority: slotframe 0 (common) wins over slotframe 1 (unicast) on coincident slots (tsch.py _select_active_cell); Contiki gives the lower handle priority too, but there handle 1 is unicast and handle 2 common.
- **Orchestra (receiver-based, RPL non-storing rule set) — TSCH-Sim:** rpl_ns rule installs TX|SHARED on every unicast slot and picks the receiver's slot per packet (scheduler_orchestra.mjs ns_init/ns_select_packet); Contiki installs TX only at the neighbor's slot.
- **Orchestra SB (sender-based, RPL storing rule) — 6TiSCH Sim.:** Non-storing RPL in the 6TiSCH Simulator: the parent learns its children from DAOs that a child unicasts to it naming it as parent (storing-mode RPL learns them the same way); children expire after 3 DAO periods (180 s). No EB slotframe: EBs and DIOs use the Minimal cell of slotframe 0 (length 31) in the default_common role; slotframe 0 has priority over slotframe 1 on coincident slots. Downward unicast uses the common cell (no downward data in the scenario).
- **Orchestra SB (sender-based, RPL storing rule) — Cooja (ref.):** Scenario deviation: RPL Classic in storing mode (MOP 2) instead of RPL-Lite, because the rule needs the child set (uip-ds6-route callbacks); OF0 and DIS 30 s are kept.
- **Orchestra SB (sender-based, RPL storing rule) — TSCH-Sim:** TSCH-Sim RPL is storing-only (no MOP switch; docs/tmp/bench_v1_tschsim_audit_20261210.md q5) - the same for every submission.
- **Orchestra link-based (ALICE-inspired, RPL storing) — 6TiSCH Sim.:** Non-storing RPL in the 6TiSCH Simulator: the parent learns its children from DAOs that a child unicasts to it naming it as parent (storing-mode RPL learns them the same way); children expire after 3 DAO periods (180 s). No EB slotframe: EBs and DIOs use the Minimal cell of slotframe 0 (length 31) in the default_common role; slotframe 0 has priority over slotframe 1 on coincident slots. Downward unicast uses the common cell (no downward data in the scenario).
- **Orchestra link-based (ALICE-inspired, RPL storing) — Cooja (ref.):** Scenario deviation: RPL Classic in storing mode (MOP 2) instead of RPL-Lite, because the rule needs the child set (uip-ds6-route callbacks); OF0 and DIS 30 s are kept.
- **Orchestra link-based (ALICE-inspired, RPL storing) — TSCH-Sim:** TSCH-Sim RPL is storing-only (no MOP switch; docs/tmp/bench_v1_tschsim_audit_20261210.md q5) - the same for every submission.

## Reproduce

```bash
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 \
    --submissions minimal orchestra orchestra_sender orchestra_link dedicated_static \
    --profiles R1_light R2_mod R3_heavy --seeds 10 -P 8 --max-cooja 4
python3 benchmark/leaderboard/build_leaderboard.py
```
