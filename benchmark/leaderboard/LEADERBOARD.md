# TSCH Benchmark Leaderboard

_Generated 2026-12-10 15:42 by `benchmark/leaderboard/build_leaderboard.py`. Do not edit by hand._

Cooja/Contiki-NG is the **high-fidelity reference simulator**; ranks use only Cooja results. 6TiSCH Simulator and TSCH-Sim columns show how each scheduler behaves there and how well they agree with Cooja (CSCS).

- Components 1–3 (collapse probability, healthy mode, collapse mode): `[VERIFIED]` definitions from `docs/POC_V4_RESULTS.md` §1; collapse = PDR_net < 0.95 or mean latency > 10 s.
- Ranking rule and CSCS: `[PROPOSED]`.
- **Preliminary:** n = 10 seeds per cell. With 3 seeds, Jeffreys 95% intervals for P_collapse are wide (0/3 → [0, 0.54]).

## Overall

| Scenario | # | Scheduler | Mean rank | Cooja P_collapse (mean over profiles) | CSCS (mean) | Profiles |
|---|---|---|---|---|---|---|
| tree16_v3 | 1 | Dedicated static (centralized, collision-free) | 1.00 | 0.00 | 0.81 | 3 |
| tree16_v3 | 2 | Orchestra link-based (ALICE-inspired, RPL storing) | 2.00 | 0.00 | 0.74 | 3 |
| tree16_v3 | 3 | Orchestra SB (sender-based, RPL storing rule) | 3.00 | 0.00 | 0.74 | 3 |
| tree16_v3 | 4 | Orchestra (receiver-based, RPL non-storing rule set) | 4.00 | 0.00 | 0.75 | 3 |
| tree16_v3 | 5 | 6TiSCH Minimal (RFC 8180) | 5.00 | 0.53 | 0.16 | 3 |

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
