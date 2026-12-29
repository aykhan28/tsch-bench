# TSCH Benchmark Leaderboard

_Generated 2026-12-29 11:48 by `benchmark/leaderboard/build_leaderboard.py`. Do not edit by hand._

Cooja/Contiki-NG is the **high-fidelity reference simulator**; ranks use only Cooja results. 6TiSCH Simulator and TSCH-Sim columns show how each scheduler behaves there and how well they agree with Cooja (CSCS).

- Components 1–3 (collapse probability, healthy mode, collapse mode): three-component structure `[VERIFIED]` in `docs/POC_V4_RESULTS.md` §1.
- **Collapse rule (v2, since v1.5) `[PROPOSED]`:** a run is *not formed* when fewer than 80 % of the senders were synchronised with an RPL parent before the end of the warm-up; otherwise it *collapses* when PDR against the offered load is below 0.90 or the mean latency is above 10 s. P_collapse counts both. The v1 rule (PDR_net < 0.95 or latency > 10 s) left silent nodes out of PDR_net; see `docs/METRIC_REVISION_V1_5.md`. The threshold matters: see the sweep there.
- TSCH-Sim results use upstream TSCH-Sim `2fe2cea` (timer heap fix for edi-riga/tsch-sim#37 in PR #38; no link penalty for local drops in PR #39, `docs/TSCHSIM_PR39.md`).
- *Static collision-free schedule* is a control reference (offline, topology-aware, dedicated cells): shown, not ranked.
- Ranking rule and CSCS: `[PROPOSED]`.
- n = 5/10 seeds per cell. Jeffreys 95% intervals are wide at this n (0/10 → [0, 0.22]; 0/5 → [0, 0.38]).

## Overall

| Scenario | # | Scheduler | Mean rank | Cooja P_collapse (mean over profiles) | CSCS (mean) | Profiles |
|---|---|---|---|---|---|---|
| t_deep_20n | 1 | Orchestra (receiver-based, RPL non-storing rule set) | 1.00 | 0.00 | 0.43 | 2 |
| t_deep_20n | 2 | 6TiSCH Minimal (RFC 8180) | 2.00 | 1.00 | 0.36 | 2 |
| t_dense_24n | 1 | Orchestra (receiver-based, RPL non-storing rule set) | 1.00 | 0.90 | 0.01 | 2 |
| t_dense_24n | 2 | 6TiSCH Minimal (RFC 8180) | 1.50 | 1.00 | 0.47 | 2 |
| t_small_10n | 1 | Orchestra (receiver-based, RPL non-storing rule set) | 1.00 | 0.00 | 0.77 | 2 |
| t_small_10n | 2 | 6TiSCH Minimal (RFC 8180) | 2.00 | 0.00 | 0.72 | 2 |
| tree16_v3 | 1 | Orchestra SB (sender-based, RPL storing rule) | 1.33 | 0.00 | 0.76 | 3 |
| tree16_v3 | 2 | Orchestra link-based (ALICE-inspired, RPL storing) | 2.00 | 0.00 | 0.76 | 3 |
| tree16_v3 | 3 | Orchestra (receiver-based, RPL non-storing rule set) | 2.67 | 0.00 | 0.75 | 3 |
| tree16_v3 | 4 | 6TiSCH Minimal (RFC 8180) | 4.00 | 0.77 | 0.24 | 3 |

## t_deep_20n / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 5/5 (5 nf) | 0/5 | **0/5** [0.00, 0.38] | 1.004 | 0.50 | 2.76 | — | 0.00 [0.00, 0.00] | 0.91 [0.89, 0.93] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 5/5 (5 nf) | 0/5 | **5/5 (2 nf)** [0.62, 1.00] | — | — | — | 0.181 | 0.34 [0.29, 0.40] | 0.00 [0.00, 0.00] |
| ref | Static collision-free schedule (control reference) | port / port / port | 5/5 (5 nf) | 0/5 | **0/5** [0.00, 0.38] | 1.004 | 0.14 | 4.72 | — | 0.00 [0.00, 0.00] | 0.91 [0.91, 0.92] |

## t_deep_20n / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 5/5 (5 nf) | 0/5 | **0/5** [0.00, 0.38] | 1.001 | 0.53 | 2.78 | — | 0.00 [0.00, 0.00] | 0.81 [0.77, 0.86] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 5/5 (5 nf) | 5/5 | **5/5 (3 nf)** [0.62, 1.00] | — | — | — | 0.179 | 0.44 [0.36, 0.46] | 0.66 [0.53, 0.78] |
| ref | Static collision-free schedule (control reference) | port / port / port | 5/5 (5 nf) | 0/5 | **1/5 (1 nf)** [0.02, 0.63] | 1.001 | 0.14 | 4.73 | 0.960 | 0.03 [0.00, 0.25] | 0.58 [0.15, 0.92] |

## t_dense_24n / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **4/5** [0.37, 0.98] | 0.928 | 0.24 | 2.76 | 0.784 | 0.02 [0.00, 0.16] | 0.03 [0.00, 0.25] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 5/5 (5 nf) | 5/5 (1 nf) | **5/5 (5 nf)** [0.62, 1.00] | — | — | — | 0.127 | 0.47 [0.41, 0.49] | 0.49 [0.44, 0.56] |
| ref | Static collision-free schedule (control reference) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.003 | 0.15 | 2.87 | — | 0.73 [0.72, 0.74] | 0.92 [0.91, 0.93] |

## t_dense_24n / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6TiSCH Minimal (RFC 8180) | native / native / native | 5/5 (4 nf) | 5/5 (1 nf) | **5/5 (5 nf)** [0.62, 1.00] | — | — | — | 0.109 | 0.46 [0.42, 0.48] | 0.48 [0.43, 0.53] |
| 1 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **5/5** [0.62, 1.00] | — | — | — | 0.852 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| ref | Static collision-free schedule (control reference) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.001 | 0.16 | 2.88 | — | 0.74 [0.74, 0.74] | 0.92 [0.92, 0.93] |

## t_small_10n / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.003 | 0.23 | 2.75 | — | 0.64 [0.62, 0.65] | 0.89 [0.86, 0.92] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.003 | 0.88 | 1.00 | — | 0.65 [0.61, 0.70] | 0.90 [0.86, 0.92] |
| ref | Static collision-free schedule (control reference) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.003 | 0.15 | 2.96 | — | 0.73 [0.72, 0.73] | 0.91 [0.90, 0.92] |

## t_small_10n / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.24 | 2.76 | — | 0.66 [0.64, 0.67] | 0.87 [0.84, 0.90] |
| 2 | 6TiSCH Minimal (RFC 8180) | native / native / native | 2/5 | 0/5 | **0/5** [0.00, 0.38] | 0.997 | 1.54 | 0.99 | — | 0.41 [0.13, 0.64] | 0.91 [0.86, 0.92] |
| ref | Static collision-free schedule (control reference) | port / port / port | 0/5 | 0/5 | **0/5** [0.00, 0.38] | 1.000 | 0.15 | 2.97 | — | 0.73 [0.73, 0.73] | 0.91 [0.91, 0.92] |

## tree16_v3 / R1_light

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra SB (sender-based, RPL storing rule) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.003 | 0.27 | 4.24 | — | 0.65 [0.64, 0.65] | 0.88 [0.88, 0.88] |
| 2 | Orchestra link-based (ALICE-inspired, RPL storing) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.002 | 0.21 | 4.24 | — | 0.65 [0.64, 0.65] | 0.88 [0.88, 0.88] |
| 3 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.002 | 0.32 | 2.76 | — | 0.63 [0.63, 0.64] | 0.91 [0.89, 0.92] |
| 4 | 6TiSCH Minimal (RFC 8180) | native / native / native | 5/10 | 0/10 | **4/10 (1 nf)** [0.15, 0.70] | 1.000 | 1.79 | 0.99 | 0.135 | 0.39 [0.22, 0.46] | 0.32 [0.13, 0.58] |
| ref | Static collision-free schedule (control reference) | port / port / port | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.003 | 0.15 | 3.49 | — | 0.73 [0.72, 0.73] | 0.92 [0.91, 0.92] |

## tree16_v3 / R2_mod

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra SB (sender-based, RPL storing rule) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.003 | 0.27 | 4.25 | — | 0.65 [0.64, 0.65] | 0.88 [0.88, 0.88] |
| 2 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.001 | 0.34 | 2.76 | — | 0.65 [0.64, 0.67] | 0.88 [0.85, 0.89] |
| 3 | Orchestra link-based (ALICE-inspired, RPL storing) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 0.999 | 0.21 | 4.25 | — | 0.64 [0.64, 0.65] | 0.88 [0.87, 0.88] |
| 4 | 6TiSCH Minimal (RFC 8180) | native / native / native | 9/10 | 0/10 | **9/10** [0.62, 0.99] | 0.996 | 2.34 | 0.99 | 0.397 | 0.44 [0.28, 0.46] | 0.01 [0.00, 0.08] |
| ref | Static collision-free schedule (control reference) | port / port / port | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.002 | 0.15 | 3.50 | — | 0.73 [0.73, 0.73] | 0.92 [0.91, 0.92] |

## tree16_v3 / R3_heavy

| # | Scheduler | Fidelity (6TiSCH / TSCH-Sim / Cooja) | P_collapse 6TiSCH | P_collapse TSCH-Sim | **P_collapse Cooja** [95% CI] | Cooja healthy PDR (offered) | Cooja healthy latency [s] | Cooja healthy DC [%] | Cooja collapse-mode PDR (offered) | CSCS 6TiSCH [90% CI] | CSCS TSCH-Sim [90% CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Orchestra link-based (ALICE-inspired, RPL storing) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.21 | 4.25 | — | 0.65 [0.65, 0.65] | 0.88 [0.87, 0.88] |
| 2 | Orchestra SB (sender-based, RPL storing rule) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.27 | 4.25 | — | 0.65 [0.65, 0.65] | 0.88 [0.88, 0.88] |
| 3 | Orchestra (receiver-based, RPL non-storing rule set) | port / native / native | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.35 | 2.77 | — | 0.64 [0.64, 0.65] | 0.81 [0.75, 0.85] |
| 4 | 6TiSCH Minimal (RFC 8180) | native / native / native | 8/10 | 1/10 | **10/10** [0.78, 1.00] | — | — | — | 0.149 | 0.26 [0.18, 0.34] | 0.03 [0.00, 0.09] |
| ref | Static collision-free schedule (control reference) | port / port / port | 0/10 | 0/10 | **0/10** [0.00, 0.22] | 1.000 | 0.14 | 3.50 | — | 0.73 [0.73, 0.73] | 0.92 [0.91, 0.92] |

## Component details (all simulators)

Healthy mode: median [IQR]. Collapse mode: median [min–max]. DC in %; latency in s; control in packets/node/min. PDR is against the offered load; nf = not formed.

### t_deep_20n / R1_light

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.864 [0.853–0.883] | 0.4 [0.4–0.4] |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.996 [0.988–1.001] | 0.52 [0.52–0.53] | 2.07 [2.07–2.07] | 4.5 [4.5–4.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.004 [1.001–1.004] | 0.50 [0.50–0.52] | 2.76 [2.76–2.76] | 4.5 [4.5–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.745 [0.650–0.794] | 5.1 [3.6–7.3] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.993 [0.993–1.001] | 3.68 [3.48–4.30] | 0.81 [0.81–0.81] | 4.6 [4.6–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] (2 nf) | — | — | — | — | 0.181 [0.054–0.769] | 17.5 [3.4–43.8] |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.864 [0.861–0.872] | 0.1 [0.1–0.1] |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.996 [0.996–1.001] | 0.13 [0.13–0.13] | 3.51 [3.51–3.51] | 4.5 [4.5–4.5] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.004 [1.004–1.007] | 0.14 [0.14–0.14] | 4.72 [4.72–4.72] | 4.5 [4.5–4.5] | — | — |

### t_deep_20n / R3_heavy

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.866 [0.853–0.869] | 0.4 [0.4–0.6] |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.991 [0.991–0.992] | 0.59 [0.55–0.60] | 2.11 [2.10–2.11] | 4.8 [4.6–4.9] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.001 [0.999–1.001] | 0.53 [0.52–0.54] | 2.78 [2.78–2.78] | 4.5 [4.5–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.680 [0.547–0.723] | 8.3 [5.5–13.7] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.746 [0.526–0.873] | 27.1 [26.2–42.4] |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] (3 nf) | — | — | — | — | 0.179 [0.043–0.251] | 25.6 [17.4–42.4] |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.869 [0.868–0.869] | 0.1 [0.1–0.1] |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.999 [0.997–1.000] | 0.13 [0.13–0.13] | 3.54 [3.54–3.54] | 4.5 [4.5–4.6] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 5 | 1/5 = 0.20 [0.02, 0.63] (1 nf) | 1.001 [1.000–1.002] | 0.14 [0.14–0.14] | 4.73 [4.73–4.73] | 4.5 [4.5–4.5] | 0.960 [0.960–0.960] | 0.1 [0.1–0.1] |

### t_dense_24n / R1_light

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.983 [0.981–0.988] | 0.38 [0.38–0.41] | 2.18 [2.17–2.24] | 24.4 [24.3–24.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.986 [0.981–0.997] | 0.28 [0.27–0.29] | 2.06 [2.06–2.07] | 4.7 [4.6–4.7] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 4/5 = 0.80 [0.37, 0.98] | 0.928 [0.928–0.928] | 0.24 [0.24–0.24] | 2.76 [2.76–2.76] | 4.5 [4.5–4.5] | 0.784 [0.682–0.885] | 0.2 [0.2–0.3] |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.506 [0.372–0.542] | 4.3 [3.6–5.1] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 5/5 = 1.00 [0.62, 1.00] (1 nf) | — | — | — | — | 0.196 [0.120–0.297] | 36.5 [23.2–50.0] |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.127 [0.076–0.207] | 16.7 [8.2–18.4] |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.992 [0.983–0.994] | 0.15 [0.15–0.15] | 2.31 [2.31–2.31] | 26.0 [25.8–26.0] | — | — |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.994 [0.994–0.999] | 0.14 [0.14–0.14] | 2.17 [2.17–2.17] | 4.6 [4.6–4.6] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.003 [1.003–1.003] | 0.15 [0.15–0.15] | 2.87 [2.87–2.87] | 4.6 [4.6–4.6] | — | — |

### t_dense_24n / R3_heavy

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 5/5 = 1.00 [0.62, 1.00] (4 nf) | — | — | — | — | 0.411 [0.373–0.443] | 6.3 [4.4–8.8] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 5/5 = 1.00 [0.62, 1.00] (1 nf) | — | — | — | — | 0.137 [0.080–0.187] | 48.2 [35.5–71.6] |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] (5 nf) | — | — | — | — | 0.109 [0.071–0.158] | 22.3 [18.9–30.6] |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.982 [0.980–0.983] | 0.46 [0.44–0.49] | 2.21 [2.18–2.93] | 24.3 [24.3–24.3] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.969 [0.964–0.972] | 0.32 [0.31–0.33] | 2.09 [2.08–2.09] | 4.7 [4.7–4.8] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 5/5 = 1.00 [0.62, 1.00] | — | — | — | — | 0.852 [0.696–0.892] | 0.3 [0.3–0.3] |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.990 [0.989–0.991] | 0.15 [0.15–0.15] | 2.32 [2.32–2.32] | 25.9 [25.9–26.2] | — | — |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.14 [0.14–0.14] | 2.18 [2.18–2.18] | 4.6 [4.6–4.6] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.001 [1.001–1.002] | 0.16 [0.15–0.16] | 2.88 [2.88–2.88] | 4.6 [4.6–4.6] | — | — |

### t_small_10n / R1_light

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.003 [0.997–1.003] | 0.14 [0.14–0.16] | 2.11 [2.11–2.11] | 28.2 [28.0–28.4] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.997 [0.997–0.997] | 0.22 [0.22–0.25] | 2.05 [2.05–2.05] | 4.5 [4.5–4.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.003 [0.997–1.009] | 0.23 [0.22–0.24] | 2.75 [2.75–2.75] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.991 [0.991–0.997] | 1.42 [1.03–1.47] | 0.90 [0.90–0.91] | 28.5 [28.5–29.0] | — | — |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.009 [1.003–1.009] | 1.01 [0.90–1.15] | 0.78 [0.78–0.78] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.003 [0.997–1.003] | 0.88 [0.71–0.91] | 1.00 [1.00–1.00] | 4.5 [4.5–4.5] | — | — |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.997 [0.997–0.997] | 0.14 [0.14–0.15] | 2.34 [2.34–2.34] | 29.7 [29.7–29.8] | — | — |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.009 [1.003–1.009] | 0.14 [0.13–0.14] | 2.21 [2.21–2.21] | 4.5 [4.5–4.5] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.003 [1.003–1.009] | 0.15 [0.14–0.15] | 2.96 [2.96–2.96] | 4.5 [4.5–4.5] | — | — |

### t_small_10n / R3_heavy

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.003] | 0.17 [0.16–0.17] | 2.12 [2.12–2.12] | 28.0 [27.7–28.1] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.994 [0.991–1.000] | 0.25 [0.24–0.26] | 2.06 [2.06–2.06] | 4.5 [4.5–4.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [0.997–1.000] | 0.24 [0.24–0.25] | 2.76 [2.76–2.76] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 5 | 2/5 = 0.40 [0.09, 0.79] | 0.997 [0.991–1.000] | 1.56 [1.50–1.87] | 0.92 [0.92–0.99] | 28.1 [28.0–28.2] | 0.865 [0.852–0.877] | 1.6 [1.3–2.0] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 1.44 [1.39–1.94] | 0.80 [0.80–0.80] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.997 [0.994–1.000] | 1.54 [1.22–2.14] | 0.99 [0.99–0.99] | 4.5 [4.5–4.5] | — | — |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 0.997 [0.997–1.000] | 0.14 [0.14–0.15] | 2.35 [2.35–2.36] | 29.5 [29.4–30.1] | — | — |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.000] | 0.13 [0.13–0.14] | 2.23 [2.23–2.23] | 4.5 [4.5–4.5] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 5 | 0/5 = 0.00 [0.00, 0.38] | 1.000 [1.000–1.003] | 0.15 [0.15–0.15] | 2.97 [2.97–2.97] | 4.5 [4.5–4.5] | — | — |

### tree16_v3 / R1_light

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Orchestra SB (sender-based, RPL storing rule) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.988 [0.985–0.994] | 0.28 [0.28–0.28] | 1.94 [1.94–1.95] | 26.7 [26.6–26.9] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.996–1.004] | 0.26 [0.26–0.26] | 3.14 [3.14–3.14] | 4.5 [4.5–4.5] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.003 [0.999–1.008] | 0.27 [0.27–0.27] | 4.24 [4.24–4.24] | 5.5 [5.5–5.5] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.995 [0.986–0.995] | 0.22 [0.22–0.23] | 1.94 [1.94–1.94] | 27.0 [26.8–27.2] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.996–1.002] | 0.20 [0.20–0.20] | 3.14 [3.14–3.14] | 4.5 [4.5–4.5] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.002 [0.997–1.005] | 0.21 [0.21–0.21] | 4.24 [4.24–4.24] | 5.5 [5.5–5.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.988 [0.988–0.995] | 0.19 [0.19–0.21] | 2.12 [2.12–2.12] | 26.8 [26.7–27.0] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.998 [0.995–1.004] | 0.31 [0.31–0.33] | 2.06 [2.05–2.06] | 4.5 [4.5–4.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.002 [0.998–1.005] | 0.32 [0.31–0.33] | 2.76 [2.76–2.76] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 10 | 5/10 = 0.50 [0.22, 0.78] | 0.916 [0.909–0.926] | 2.49 [2.23–2.67] | 7.94 [6.78–8.28] | 24.7 [24.6–24.7] | 0.831 [0.800–0.865] | 2.3 [1.9–2.5] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.993–1.008] | 2.34 [2.01–2.73] | 0.79 [0.79–0.79] | 4.5 [4.5–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 10 | 4/10 = 0.40 [0.15, 0.70] (1 nf) | 1.000 [0.998–1.007] | 1.79 [1.70–2.00] | 0.99 [0.99–0.99] | 4.6 [4.5–4.6] | 0.135 [0.106–0.475] | 13.2 [2.7–42.0] |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.995 [0.988–0.998] | 0.15 [0.14–0.15] | 2.74 [2.74–2.74] | 28.5 [28.4–28.6] | — | — |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.997 [0.992–1.002] | 0.13 [0.13–0.13] | 2.61 [2.61–2.61] | 4.5 [4.5–4.5] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.003 [0.998–1.005] | 0.15 [0.14–0.15] | 3.49 [3.49–3.49] | 4.5 [4.5–4.5] | — | — |

### tree16_v3 / R2_mod

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Orchestra SB (sender-based, RPL storing rule) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.993 [0.990–0.994] | 0.28 [0.28–0.28] | 1.95 [1.95–1.95] | 27.0 [26.8–27.1] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.998 [0.998–1.001] | 0.26 [0.26–0.26] | 3.15 [3.15–3.15] | 4.5 [4.5–4.5] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.003 [0.995–1.005] | 0.27 [0.27–0.27] | 4.25 [4.25–4.25] | 5.5 [5.5–5.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.993 [0.990–0.995] | 0.22 [0.20–0.24] | 2.13 [2.13–2.13] | 27.0 [26.6–27.2] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.997 [0.987–1.001] | 0.34 [0.33–0.34] | 2.06 [2.06–2.07] | 4.5 [4.5–4.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.001 [0.999–1.001] | 0.34 [0.33–0.35] | 2.76 [2.76–2.76] | 4.5 [4.5–4.5] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.989 [0.987–0.991] | 0.22 [0.22–0.23] | 1.95 [1.95–1.95] | 26.9 [26.6–27.0] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.999 [0.996–1.002] | 0.20 [0.20–0.20] | 3.14 [3.14–3.14] | 4.5 [4.5–4.5] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.999 [0.998–1.005] | 0.21 [0.21–0.21] | 4.25 [4.24–4.25] | 5.5 [5.4–5.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 10 | 9/10 = 0.90 [0.62, 0.99] | 0.921 [0.921–0.921] | 3.22 [3.22–3.22] | 5.37 [5.37–5.37] | 24.6 [24.6–24.6] | 0.852 [0.811–0.893] | 2.7 [2.3–3.2] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.001 [0.995–1.002] | 3.47 [3.20–3.64] | 0.81 [0.81–0.81] | 4.6 [4.5–4.6] | — | — |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 10 | 9/10 = 0.90 [0.62, 0.99] | 0.996 [0.996–0.996] | 2.34 [2.34–2.34] | 0.99 [0.99–0.99] | 4.6 [4.6–4.6] | 0.397 [0.100–0.857] | 12.6 [1.2–19.2] |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.993 [0.990–0.994] | 0.14 [0.14–0.14] | 2.75 [2.75–2.75] | 28.3 [28.1–28.5] | — | — |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.998 [0.996–1.001] | 0.14 [0.14–0.14] | 2.62 [2.62–2.62] | 4.5 [4.5–4.5] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.002 [1.001–1.003] | 0.15 [0.14–0.15] | 3.50 [3.50–3.50] | 4.5 [4.5–4.5] | — | — |

### tree16_v3 / R3_heavy

| Scheduler | Simulator | Adapter | n | P_collapse [Jeffreys 95% CI] | Healthy PDR | Healthy latency | Healthy DC | Healthy control | Collapse PDR | Collapse latency |
|---|---|---|---|---|---|---|---|---|---|---|
| Orchestra link-based (ALICE-inspired, RPL storing) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.990 [0.990–0.991] | 0.23 [0.22–0.23] | 1.96 [1.96–1.96] | 26.9 [26.7–27.0] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.999–1.000] | 0.20 [0.20–0.20] | 3.15 [3.15–3.15] | 4.5 [4.5–4.5] | — | — |
| Orchestra link-based (ALICE-inspired, RPL storing) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.999–1.002] | 0.21 [0.21–0.22] | 4.25 [4.25–4.25] | 5.5 [5.5–5.5] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.991 [0.990–0.991] | 0.28 [0.28–0.28] | 1.96 [1.96–1.96] | 26.9 [26.8–27.0] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.000] | 0.26 [0.26–0.26] | 3.16 [3.16–3.16] | 4.5 [4.5–4.5] | — | — |
| Orchestra SB (sender-based, RPL storing rule) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.999–1.001] | 0.27 [0.27–0.27] | 4.25 [4.25–4.25] | 5.5 [5.5–5.5] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.991 [0.990–0.993] | 0.23 [0.22–0.23] | 2.14 [2.14–2.14] | 26.8 [26.7–26.9] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | TSCH-Sim | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.993 [0.985–0.995] | 0.36 [0.34–0.38] | 2.08 [2.08–2.10] | 4.5 [4.5–4.6] | — | — |
| Orchestra (receiver-based, RPL non-storing rule set) | Cooja (ref.) | native | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.997–1.002] | 0.35 [0.34–0.36] | 2.77 [2.77–2.77] | 4.5 [4.5–4.5] | — | — |
| 6TiSCH Minimal (RFC 8180) | 6TiSCH Sim. | native | 10 | 8/10 = 0.80 [0.50, 0.96] | 0.921 [0.912–0.929] | 3.61 [3.60–3.63] | 6.59 [5.79–7.40] | 24.5 [24.4–24.6] | 0.845 [0.756–0.891] | 3.3 [2.8–4.1] |
| 6TiSCH Minimal (RFC 8180) | TSCH-Sim | native | 10 | 1/10 = 0.10 [0.01, 0.38] | 0.997 [0.985–0.998] | 6.78 [5.38–7.08] | 0.83 [0.82–0.83] | 4.6 [4.6–4.7] | 0.921 [0.921–0.921] | 11.1 [11.1–11.1] |
| 6TiSCH Minimal (RFC 8180) | Cooja (ref.) | native | 10 | 10/10 = 1.00 [0.78, 1.00] | — | — | — | — | 0.149 [0.005–0.347] | 18.3 [0.2–36.6] |
| Static collision-free schedule (control reference) | 6TiSCH Sim. | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 0.994 [0.992–0.995] | 0.15 [0.14–0.15] | 2.76 [2.76–2.76] | 28.4 [28.3–28.6] | — | — |
| Static collision-free schedule (control reference) | TSCH-Sim | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [0.998–1.000] | 0.13 [0.13–0.14] | 2.63 [2.63–2.63] | 4.5 [4.5–4.5] | — | — |
| Static collision-free schedule (control reference) | Cooja (ref.) | port | 10 | 0/10 = 0.00 [0.00, 0.22] | 1.000 [1.000–1.001] | 0.14 [0.14–0.15] | 3.50 [3.50–3.50] | 4.5 [4.5–4.5] | — | — |


## Declared adapter deviations

- **Orchestra (receiver-based, RPL non-storing rule set) — 6TiSCH Sim.:** No EB slotframe: EBs and DIOs use the Minimal cell of slotframe 0 (length 31), which plays the default_common role. Receiver hash: MSF SAX hash, slot = 1 + h mod 16, channel = h mod 4 (Contiki: linkaddr hash mod 17). Unicast TX cell to a neighbor is installed on demand while packets are queued (tsch.py:453-491), not on time-source change. Slot priority: slotframe 0 (common) wins over slotframe 1 (unicast) on coincident slots (tsch.py _select_active_cell); Contiki gives the lower handle priority too, but there handle 1 is unicast and handle 2 common.
- **Orchestra (receiver-based, RPL non-storing rule set) — TSCH-Sim:** rpl_ns rule installs TX|SHARED on every unicast slot and picks the receiver's slot per packet (scheduler_orchestra.mjs ns_init/ns_select_packet); Contiki installs TX only at the neighbor's slot.
- **Orchestra SB (sender-based, RPL storing rule) — 6TiSCH Sim.:** Non-storing RPL in the 6TiSCH Simulator: the parent learns its children from DAOs that a child unicasts to it naming it as parent (storing-mode RPL learns them the same way); children expire after 3 DAO periods (180 s). No EB slotframe: EBs and DIOs use the Minimal cell of slotframe 0 (length 31) in the default_common role; slotframe 0 has priority over slotframe 1 on coincident slots. Downward unicast uses the common cell (no downward data in the scenario).
- **Orchestra SB (sender-based, RPL storing rule) — Cooja (ref.):** Scenario deviation: RPL Classic in storing mode (MOP 2) instead of RPL-Lite, because the rule needs the child set (uip-ds6-route callbacks); OF0 and DIS 30 s are kept.
- **Orchestra SB (sender-based, RPL storing rule) — TSCH-Sim:** TSCH-Sim RPL is storing-only (no MOP switch; docs/tmp/bench_v1_tschsim_audit_20261210.md q5) - the same for every submission.
- **Orchestra link-based (ALICE-inspired, RPL storing) — 6TiSCH Sim.:** Non-storing RPL in the 6TiSCH Simulator: the parent learns its children from DAOs that a child unicasts to it naming it as parent (storing-mode RPL learns them the same way); children expire after 3 DAO periods (180 s). No EB slotframe: EBs and DIOs use the Minimal cell of slotframe 0 (length 31) in the default_common role; slotframe 0 has priority over slotframe 1 on coincident slots. Downward unicast uses the common cell (no downward data in the scenario).
- **Orchestra link-based (ALICE-inspired, RPL storing) — Cooja (ref.):** Scenario deviation: RPL Classic in storing mode (MOP 2) instead of RPL-Lite, because the rule needs the child set (uip-ds6-route callbacks); OF0 and DIS 30 s are kept.
- **Orchestra link-based (ALICE-inspired, RPL storing) — TSCH-Sim:** TSCH-Sim RPL is storing-only (no MOP switch; docs/tmp/bench_v1_tschsim_audit_20261210.md q5) - the same for every submission.
- **Static collision-free schedule (control reference) — 6TiSCH Sim.:** Slotframe 0 Minimal cell wins over a dedicated cell on coincident slots (slot 0 is never used by dedicated cells, so this never happens).
- **Static collision-free schedule (control reference) — Cooja (ref.):** Shared cell is Orchestra default_common (slot 0, channel offset 0, link type ADVERTISING because EBSF_PERIOD = 0) instead of tsch_schedule_create_minimal; equivalent single shared cell.

## Reproduce

```bash
python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 \
    --submissions minimal orchestra orchestra_sender orchestra_link dedicated_static \
    --profiles R1_light R2_mod R3_heavy --seeds 10 -P 8 --max-cooja 4
# TSCH-Sim at upstream commit 2fe2cea (see README, Setup)
python3 benchmark/leaderboard/build_leaderboard.py
```
