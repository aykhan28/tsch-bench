#!/usr/bin/env python3
"""Tri-modal scorer: the three-component evaluation established in PoC v4, plus a Cross-Simulator
Consistency Score (CSCS).

Background [VERIFIED, docs/POC_V4_RESULTS.md]: run-level KPIs in the stressed v3 scenario are bimodal
(healthy vs. collapsed runs); a single Gaussian summary produced impossible prediction intervals, a
two-component (hurdle/mixture) description did not. A scheduler is therefore scored per
(traffic profile, simulator) cell on three separate components:

  1. P_collapse        probability that a run does not end healthy (scenario collapse_rule, v2 rule since v1.5:
                       the network did not form, or PDR against the offered load < 0.90, or mean latency > 10 s;
                       see harness/kpi_outcome.py). Point estimate k/n, Jeffreys Beta(k+.5, n-k+.5) 95 % interval.
                       k counts not-formed and collapsed runs; the not-formed count is reported separately.
  2. Healthy mode      distribution of PDR, latency, duty cycle, control rate over healthy runs.
  3. Collapse mode     the same over the other runs (how bad a collapse is, not only how often).

Until v1.4 the rule was PDR_net < 0.95 or mean latency > 10 s. PDR_net leaves silent nodes out of both sums, so
a network in which most nodes never sent anything could count as healthy. Each KPI record keeps that verdict as
collapse_v1.

CSCS [PROPOSED]: agreement of a source simulator s (6TiSCH Simulator, TSCH-Sim) with the high-fidelity
reference simulator (Cooja/Contiki-NG), on all three components:

  CSCS_s = (1 - |p_s - p_ref|) * [ (1 - p_ref) * A_healthy + p_ref * A_collapse ]
  A_mode = mean over metrics m of exp(-W1(T_m(x_s), T_m(x_ref)) / tau_m)     (W1 = 1-D Wasserstein distance)
  A_mode = 0 if the mode occurs in the reference but not in s;  p = k/n.

T_m maps each metric to an unbounded scale (logit for PDR and duty cycle, log for latency and control
rate) and tau_m = 1 on that scale (a W1 shift of one unit, e.g. an e-fold change in odds, gives 0.37). CSCS is in
[0, 1]; 1 = same collapse frequency and same mode-conditional distributions. A 90 % percentile bootstrap
interval (seeds resampled within each simulator) is reported because n per cell is small.

CSCS is a property of the scheduler *as simulated*: a low CSCS means that results obtained with the
cheaper simulators for this scheduler should not be trusted to transfer to Cooja.
"""
import math
import zlib

import numpy as np
from scipy import stats

SIMS = ["6tisch", "tschsim", "cooja"]
REF = "cooja"
METRICS = ["pdr", "lat_s", "dc", "ctrl_rate"]
EXTRA = ["pdr_net", "pdr_offered", "participation"]   # described per mode, not used in CSCS
TAU = {"pdr": 1.0, "lat_s": 1.0, "dc": 1.0, "ctrl_rate": 1.0}
B_BOOT = 400


def _logit(x):
    x = np.clip(np.asarray(x, float), 1e-3, 1 - 1e-3)
    return np.log(x / (1 - x))


def _log(x):
    return np.log(np.clip(np.asarray(x, float), 1e-6, None))


T = {"pdr": _logit, "dc": _logit, "lat_s": _log, "ctrl_rate": _log}


def _desc(vals):
    v = np.array([x for x in vals if x is not None and not (isinstance(x, float) and math.isnan(x))], float)
    if not len(v):
        return None
    q = np.percentile(v, [0, 25, 50, 75, 100])
    return {"n": int(len(v)), "mean": float(v.mean()), "median": float(q[2]), "q25": float(q[1]),
            "q75": float(q[3]), "min": float(q[0]), "max": float(q[4])}


def component_cell(kpis):
    """kpis: list of KPI dicts of one (profile, sim) cell -> the three components."""
    n = len(kpis)
    k = sum(r["collapse"] for r in kpis)
    k_nf = sum(1 for r in kpis if r.get("state") == "not_formed")
    k_v1 = sum(r.get("collapse_v1", 0) for r in kpis)
    lo, hi = (stats.beta.ppf([0.025, 0.975], k + 0.5, n - k + 0.5) if n else (np.nan, np.nan))
    healthy = [r for r in kpis if not r["collapse"]]
    coll = [r for r in kpis if r["collapse"]]
    return {
        "n": n,
        "c1_collapse": {"k": int(k), "k_not_formed": int(k_nf), "p": (k / n) if n else None,
                        "ci95_jeffreys": [float(lo), float(hi)] if n else None, "k_v1": int(k_v1)},
        "c2_healthy": {m: _desc([r.get(m) for r in healthy]) for m in METRICS + EXTRA} if healthy else None,
        "c3_collapse": {m: _desc([r.get(m) for r in coll]) for m in METRICS + EXTRA} if coll else None,
        "pdr_net": _desc([r.get("pdr_net") for r in kpis]),
        "pdr_offered": _desc([r.get("pdr_offered") for r in kpis]),
        "participation": _desc([r.get("participation") for r in kpis]),
        "all": {m: _desc([r.get(m) for r in kpis]) for m in METRICS},
    }


def _agree(xs, xr):
    """mean_m exp(-W1/tau) between two lists of KPI dicts (same mode)."""
    a = []
    for m in METRICS:
        s = [r[m] for r in xs if r.get(m) is not None]
        t = [r[m] for r in xr if r.get(m) is not None]
        if s and t:
            a.append(math.exp(-stats.wasserstein_distance(T[m](s), T[m](t)) / TAU[m]))
    return float(np.mean(a)) if a else 0.0


def cscs(src, ref):
    """src, ref: KPI dict lists of one profile. Returns CSCS and its parts."""
    if not src or not ref:
        return None
    ps = np.mean([r["collapse"] for r in src])
    pr = np.mean([r["collapse"] for r in ref])
    hs, hr = [r for r in src if not r["collapse"]], [r for r in ref if not r["collapse"]]
    cs, cr = [r for r in src if r["collapse"]], [r for r in ref if r["collapse"]]
    ah = _agree(hs, hr) if (hs and hr) else 0.0
    ac = _agree(cs, cr) if (cs and cr) else 0.0
    c1 = 1.0 - abs(ps - pr)
    mode = (1 - pr) * ah + pr * ac
    return {"cscs": float(c1 * mode), "c1_agreement": float(c1), "a_healthy": ah if hr else None,
            "a_collapse": ac if cr else None, "p_src": float(ps), "p_ref": float(pr)}


def cscs_boot(src, ref, seed=0):
    rng = np.random.default_rng(seed)
    v = []
    for _ in range(B_BOOT):
        s = [src[i] for i in rng.integers(0, len(src), len(src))]
        r = [ref[i] for i in rng.integers(0, len(ref), len(ref))]
        v.append(cscs(s, r)["cscs"])
    return [float(np.percentile(v, 5)), float(np.percentile(v, 95))]


def score_submission(scenario, submission, records):
    """records: run records from run_benchmark (with 'kpi'). Returns the scores document."""
    profiles = [p for p in scenario["traffic"]["profiles"] if any(r["profile"] == p for r in records)]
    cells, problems = {}, []
    by = {}
    for r in records:
        if r.get("kpi") is None:
            problems.append({k: r.get(k) for k in ("sim", "profile", "seed", "exit_code", "error")})
            continue
        by.setdefault((r["profile"], r["sim"]), []).append(r["kpi"])
    for p in profiles:
        cells[p] = {}
        for sim in SIMS:
            fid = submission["adapters"].get(sim, {}).get("fidelity", "unavailable")
            k = by.get((p, sim), [])
            cells[p][sim] = dict(component_cell(k), fidelity=fid) if k else {"n": 0, "fidelity": fid}
    cons = {}
    for p in profiles:
        cons[p] = {}
        ref = by.get((p, REF), [])
        for sim in ("6tisch", "tschsim"):
            src = by.get((p, sim), [])
            c = cscs(src, ref)
            if c:
                c["ci90_boot"] = cscs_boot(src, ref, seed=zlib.crc32((p + sim).encode()))
            cons[p][sim] = c
    flat = [cons[p][s]["cscs"] for p in profiles for s in ("6tisch", "tschsim") if cons[p].get(s)]
    per_sim = {s: (float(np.mean([cons[p][s]["cscs"] for p in profiles if cons[p].get(s)]))
                   if any(cons[p].get(s) for p in profiles) else None) for s in ("6tisch", "tschsim")}
    ref_p = [cells[p][REF]["c1_collapse"]["p"] for p in profiles if cells[p][REF].get("n")]
    ref_pdr_h = [cells[p][REF]["c2_healthy"]["pdr"]["median"] for p in profiles
                 if cells[p][REF].get("n") and cells[p][REF].get("c2_healthy")]
    return {
        "scenario": scenario["id"], "submission": submission["id"], "name": submission["name"],
        "category": submission["category"], "version": submission["version"],
        "reference": bool(submission.get("reference", False)),
        "fidelity": {s: submission["adapters"].get(s, {}).get("fidelity", "unavailable") for s in SIMS},
        "deviations": {s: submission["adapters"].get(s, {}).get("deviations", []) for s in SIMS},
        "cooja_routing": submission["adapters"].get("cooja", {}).get("routing", "rpl-lite"),
        "reference_simulator": "cooja (high-fidelity reference simulator)",
        "collapse_rule": scenario["measurement"]["collapse_rule"],
        "seeds": sorted({r["seed"] for r in records}),
        "profiles": profiles,
        "cells": cells,
        "consistency": cons,
        "summary": {
            "ref_p_collapse_mean": float(np.mean(ref_p)) if ref_p else None,
            "ref_healthy_pdr_median_mean": float(np.mean(ref_pdr_h)) if ref_pdr_h else None,
            "cscs_mean": float(np.mean(flat)) if flat else None,
            "cscs_by_sim": per_sim,
            "n_runs": len(records), "n_failed": len(problems),
        },
        "problems": problems,
        "tags": {"components_1_3": "[VERIFIED] three-component structure from docs/POC_V4_RESULTS.md section 1; "
                                   "[PROPOSED] v2 collapse rule (v1.5), see docs/METRIC_REVISION_V1_5.md",
                 "cscs": "[PROPOSED] new in the benchmark; not validated against an external criterion"},
    }
