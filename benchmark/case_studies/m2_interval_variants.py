#!/usr/bin/env python3
"""M2 predictive intervals with a scheduler-level variance term (docs/M2_SCHEDULER_VARIANCE.md).

v1.6 M2 (analyze_case_studies.py) predicts the Cooja healthy mode of a held-out scheduler as
    T(y) = a + b * T(x) + e,   e drawn from the run-level residuals of the training fit,
with (a, b) from a cluster bootstrap over (scheduler, profile) cells. With 30 seeds this misses Orchestra RB
completely in latency and DC (docs/SEEDS30_CRITICAL_CELLS.md): the residual pool describes how runs scatter around the
line for the training schedulers, not how far a *new* scheduler can sit from it.

This script keeps everything else of M2 (M1 collapse probability and collapse mode, transforms, bootstrap, LOSO) and
compares three residual models for the healthy mode:

  within      v1.6 as published (run-level residuals of the training fit).
  sched_loo   inner leave-one-scheduler-out: for every training scheduler s', refit the line without s' and take the
              residuals of s' runs; predictive residual = draw a training scheduler uniformly, then one of its
              out-of-scheduler residuals. No tuning parameter; the pool contains between-scheduler offsets as they
              appear for a scheduler the line has not seen (jackknife+-style, at scheduler level).
  sched_re    random scheduler intercept: from the training fit, scheduler means d_s of the residuals give a
              method-of-moments tau^2 = max(0, Var(d_s) - mean(s2_within_s / n_s)); predictive residual =
              tau * t_{K-1} + within-scheduler residual (K training schedulers). No tuning parameter either.

Nothing is tuned on the held-out scheduler: every quantity comes from the four training schedulers of each LOSO fold.
Outputs (--out): m2_pi_variants.json, m2_pi_variants.md.

  python3 benchmark/case_studies/m2_interval_variants.py [--results-dir DIR] [--src-seeds 3001-3030] \
      [--cooja-seeds 3001-3030] [--out DIR]
"""
import argparse
import json
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_case_studies as A  # noqa: E402

v4 = A.v4
VARIANTS = ["within", "sched_loo", "sched_re"]
LAB = {"within": "v1.6 (within-training residuals)", "sched_loo": "scheduler-LOO residual pool",
       "sched_re": "random scheduler intercept"}


def _xy(cells, metric):
    """cells: {(sub, profile): (x_median, [y runs])} -> arrays X, Y (transformed), scheduler labels, cell labels."""
    T, _ = v4.TR[metric]
    X, Y, S, C = [], [], [], []
    for (s, pr), (x, ys) in cells.items():
        for y in ys:
            X.append(float(T(np.array(x))))
            Y.append(float(T(np.array(y, float))))
            S.append(s)
            C.append((s, pr))
    return np.array(X), np.array(Y), np.array(S), C


def residual_model(cells, metric, variant, rng):
    """Returns (bootstrap (a,b) draws, sampler n -> residual draws) for the training cells."""
    cal = A.fit_cal(list(cells.values()), metric, rng)   # same (a,b) bootstrap as v1.6
    AB = np.array(cal["ab"])
    if variant == "within":
        pool = np.array(cal["res"])
        return AB, (lambda n, g: g.choice(pool, n)), {"pool_sd": float(pool.std())}
    X, Y, S, _ = _xy(cells, metric)
    subs = sorted(set(S))
    if variant == "sched_loo":
        pools = {}
        for s in subs:
            m = S != s
            a, b, _ = v4.fit_ridge1(X[m], Y[m], lam=1e-6)
            pools[s] = Y[~m] - (a + b * X[~m])
        info = {"pool_sd": float(np.concatenate(list(pools.values())).std()),
                "sched_offset": {s: float(np.mean(p)) for s, p in pools.items()}}

        def draw(n, g):
            pick = g.integers(0, len(subs), n)
            return np.array([g.choice(pools[subs[k]]) for k in pick])
        return AB, draw, info
    if variant == "sched_re":
        a, b, r = v4.fit_ridge1(X, Y, lam=1e-6)
        d = {s: r[S == s].mean() for s in subs}
        within = np.concatenate([r[S == s] - d[s] for s in subs])
        s2w = np.mean([r[S == s].var(ddof=1) / (S == s).sum() for s in subs])
        K = len(subs)
        tau2 = max(0.0, float(np.var(list(d.values()), ddof=1) - s2w))
        tau = np.sqrt(tau2)
        info = {"tau": float(tau), "within_sd": float(within.std()), "K": K, "sched_offset": {s: float(v) for s, v in d.items()}}
        return AB, (lambda n, g: tau * g.standard_t(K - 1, n) + g.choice(within, n)), info
    raise ValueError(variant)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", default=A.RESULTS)
    ap.add_argument("--src-seeds", type=A.seed_range)
    ap.add_argument("--cooja-seeds", type=A.seed_range)
    ap.add_argument("--out", default=os.path.join(HERE, "results_m2_pi"))
    a = ap.parse_args()
    A.RULE, A.RESULTS = "v2", a.results_dir
    A.SRC_SEEDS = a.src_seeds or A.SRC_SEEDS
    A.COOJA_SEEDS = a.cooja_seeds or A.COOJA_SEEDS
    A.CASE_SUBS = []
    os.makedirs(a.out, exist_ok=True)

    R = v4.load()
    A.apply_rule(R)
    modes = {(rg, i): v4.mode_primary(d) for rg in v4.REGIMES for i, d in enumerate(R[("cooja", rg)])}
    train = [(g, d, modes[(g, i)]) for g in v4.REGIMES for i, d in enumerate(R[("cooja", g)])]
    st, c_of = A.train_index(R)
    src = {s: A.sixtisch_runs(s) for s in A.BENCH_SUBS}
    coo = {s: A.cooja_runs(s) for s in A.BENCH_SUBS}
    no_healthy = [(s, pr) for s in A.BENCH_SUBS for pr in A.PROFILES if not any(not d["collapse"] for d in coo[s][pr])]
    cal_cells = {m: {(s, pr): (float(np.median(A.healthy_vals(src[s][pr], m))), A.healthy_vals(coo[s][pr], m))
                     for s in A.BENCH_SUBS for pr in A.PROFILES if (s, pr) not in no_healthy} for m in A.METRICS}

    out = {"src_seeds": [min(A.SRC_SEEDS), max(A.SRC_SEEDS)], "cooja_seeds": [min(A.COOJA_SEEDS), max(A.COOJA_SEEDS)],
           "left_out_of_calibration": ["%s/%s" % x for x in no_healthy], "cells": {}, "agg": {}, "models": {}}
    for s in A.BENCH_SUBS:
        for pr in A.PROFILES:
            runs = src[s][pr]
            c = A.c_new(st, A.cell_features(runs))
            P_ref, Sc_by = None, {}
            for m in A.METRICS:
                _, Sk, P = A.m1_predict(train, c_of, c, m, seed=zlib.crc32(("%s/%s/%s" % (s, pr, m)).encode()))
                P_ref = P if P_ref is None else P_ref
                Sc_by[m] = Sk[1]
            obs = coo[s][pr]
            cell = {}
            for m in A.METRICS:
                tr = {k: v for k, v in cal_cells[m].items() if k[0] != s}
                x = float(np.median(A.healthy_vals(runs, m)))
                T, Ti = v4.TR[m]
                cell[m] = {}
                for var in VARIANTS:
                    AB, draw, info = residual_model(tr, m, var, np.random.default_rng(1))
                    g = np.random.default_rng(zlib.crc32(("%s/%s/%s/%s" % (s, pr, m, var)).encode()))
                    n = 4000
                    ab = AB[g.integers(0, len(AB), n)]
                    Sh = Ti(ab[:, 0] + ab[:, 1] * T(np.array(x)) + draw(n, g))
                    Smix = A.mixture(P_ref, Sh, Sc_by[m] if Sc_by[m] is not None else Sh, g)
                    sc = A.score(Smix, [d[m] for d in obs])
                    ov = np.array([d[m] for d in obs if d[m] is not None and np.isfinite(d[m])], float)
                    lo, hi = sc["pi"]
                    # interval score (Gneiting & Raftery 2007), alpha = 0.05, in transformed units so metrics are comparable
                    tl, th, to = float(T(np.array(lo))), float(T(np.array(hi))), T(ov)
                    isc = float(np.mean((th - tl) + 40 * (tl - to) * (to < tl) + 40 * (to - th) * (to > th)))
                    hq = np.quantile(Sh, [0.025, 0.975])
                    cell[m][var] = {"cov": sc["cov"], "pi": sc["pi"], "crps": sc["crps"], "is_T": isc,
                                    "width_T": th - tl, "healthy_pi": [float(hq[0]), float(hq[1])],
                                    "n_obs": int(len(ov))}
                    if pr == "R1_light":
                        out["models"].setdefault(s, {}).setdefault(m, {})[var] = info
            out["cells"]["%s/%s" % (s, pr)] = cell
        print("done", s, flush=True)

    for s in A.BENCH_SUBS:
        out["agg"][s] = {}
        for var in VARIANTS:
            g = {m: {k: float(np.mean([out["cells"]["%s/%s" % (s, pr)][m][var][k] for pr in A.PROFILES]))
                     for k in ("cov", "crps", "is_T", "width_T")} for m in A.METRICS}
            g["cspa"] = float(np.mean([g[m]["cov"] for m in A.METRICS]))
            out["agg"][s][var] = g
    json.dump(out, open(os.path.join(a.out, "m2_pi_variants.json"), "w"), indent=1)
    write_md(out, a.out)


def write_md(out, d):
    L = ["# M2 predictive intervals: scheduler-level variance (LOSO, rule v2)", "",
         "6TiSCH seeds %d-%d, Cooja seeds %d-%d. Left out of the calibration (no healthy Cooja run): %s." % (
             *out["src_seeds"], *out["cooja_seeds"], ", ".join(out["left_out_of_calibration"]) or "none"), "",
         "## Table P-1: CSPA (mean 95% coverage over PDR, latency, DC, control) of each held-out scheduler", "",
         "| Held-out scheduler | " + " | ".join(LAB[v] for v in VARIANTS) + " |", "|---|" + "---|" * len(VARIANTS)]
    for s, g in out["agg"].items():
        L.append("| %s | %s |" % (s, " | ".join("%.2f" % g[v]["cspa"] for v in VARIANTS)))
    L += ["", "## Table P-2: per-metric coverage / mean 95% PI width on the transformed scale (logit or log) / "
          "interval score (lower is better)", "",
          "| Held-out | Metric | " + " | ".join(LAB[v] for v in VARIANTS) + " |", "|---|---|" + "---|" * len(VARIANTS)]
    for s, g in out["agg"].items():
        for m in A.METRICS:
            L.append("| %s | %s | %s |" % (s, A.NAMES[m], " | ".join(
                "%.2f / %.2f / %.2f" % (g[v][m]["cov"], g[v][m]["width_T"], g[v][m]["is_T"]) for v in VARIANTS)))
    L += ["", "## Table P-3: width relative to v1.6 (mean over metrics and profiles of width_T / width_T(v1.6))", "",
          "| Held-out | " + " | ".join(LAB[v] for v in VARIANTS[1:]) + " |", "|---|" + "---|" * (len(VARIANTS) - 1)]
    for s, g in out["agg"].items():
        L.append("| %s | %s |" % (s, " | ".join("%.1fx" % np.mean([g[v][m]["width_T"] / g["within"][m]["width_T"]
                                                                    for m in A.METRICS]) for v in VARIANTS[1:])))
    open(os.path.join(d, "m2_pi_variants.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
