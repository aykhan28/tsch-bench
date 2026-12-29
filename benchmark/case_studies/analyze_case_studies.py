#!/usr/bin/env python3
"""Case studies for v1.1: (A) MSF, 6TiSCH -> Cooja prediction; (B) Orchestra link-based (ALICE-inspired)
cross-simulator prediction accuracy, plus the same check on the other benchmark schedulers.

  python3 benchmark/case_studies/analyze_case_studies.py

Inputs (no new simulation here):
  - V4 training data: experiments/pilot_v3_3sim/analysis/{per_run,per_node}.csv (Minimal only, R1-R4, 10 seeds;
    loaded with scripts/analyze_poc_v4_mixture.py:load()).
  - Benchmark v1.0 raw 6TiSCH runs (benchmark/results/runs/tree16_v3/<sub>/6tisch/...) re-parsed with the PoC v3
    parser for the V4 source features (node-mean retx, drop rate).
  - Cooja runs.jsonl of the five v1.0 schedulers (ground truth of the high-fidelity reference simulator).
  - MSF runs from benchmark/case_studies/run_msf.py.

Two predictors are evaluated; both are fixed in docs/CASE_STUDIES_VALIDATION.md §1 before this script's first run.
  M1  "V4 transfer" [VERIFIED method, docs/POC_V4_RESULTS.md]: congestion index c from the 6TiSCH features
      (retx, ctrl_rate, rho_eff, drop_rate, src_collapse), standardized with the Minimal training statistics;
      hurdle/mixture model fitted on all 40 Cooja Minimal runs; prediction at c_new.
  M2  "V4-C1 + cross-scheduler calibration" [PROPOSED]: collapse probability and collapse mode from M1; healthy
      mode from a per-metric linear calibration on the transformed scale, Cooja healthy run value ~ a + b * T(6TiSCH
      healthy median of the same scheduler/profile cell), fitted across benchmark schedulers; evaluated
      leave-one-scheduler-out (LOSO).
Collapse rule: --rule v2 (default, v1.6, docs/METRIC_REVISION_V1_6.md) or --rule v1 (the v1.5 model).
Outputs: benchmark/case_studies/results/case_studies.json, tables.md, translator_model.json (for the web page).

Seed-count check (docs/SEEDS30_CRITICAL_CELLS.md): --results-dir points at another benchmark/results tree,
--src-seeds / --cooja-seeds choose the seeds (e.g. 3001-3030), --skip-msf leaves out the MSF case study.
Defaults reproduce the published v1.6 run.
"""
import argparse
import csv
import json
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
WS = os.path.dirname(BENCH)
sys.path.insert(0, os.path.join(WS, "scripts"))
sys.path.insert(0, BENCH)
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import analyze_poc_v4_mixture as v4  # noqa: E402
from harness.kpi import _module       # noqa: E402

OUT = os.path.join(HERE, "results")
RULE = "v2"            # collapse rule the models are fitted and scored on; set in main() from --rule
SC = json.load(open(os.path.join(BENCH, "scenarios", "tree16_v3.json")))
RESULTS = os.path.join(BENCH, "results")   # --results-dir
SRC_SEEDS = list(SC["seeds"]["list"])      # --src-seeds (6TiSCH)
COOJA_SEEDS = list(SC["seeds"]["list"])    # --cooja-seeds
PROFILES = ["R1_light", "R2_mod", "R3_heavy"]
BENCH_SUBS = ["minimal", "orchestra", "orchestra_sender", "orchestra_link", "dedicated_static"]
CASE_SUBS = ["msf", "msf_l101"]          # 6TiSCH only (benchmark/case_studies/run_msf.py)
METRICS = v4.METRICS                       # pdr, lat_s, dc, ctrl_rate
FEATS = ["retx", "ctrl_rate", "rho_eff", "drop_rate", "src_collapse"]   # hop is constant -> dropped in V4
QS = [0.025, 0.25, 0.5, 0.75, 0.975]
B_CAL = 400


# ------------------------------------------------------------------ data
def sixtisch_records(sub):
    """Harness run records (6TiSCH) of one submission: {(profile, seed): kpi}."""
    p = (os.path.join(RESULTS, SC["id"], sub, "runs.jsonl") if sub in BENCH_SUBS
         else os.path.join(HERE, "results", sub, "runs.jsonl"))
    out = {}
    for line in open(p):
        r = json.loads(line)
        if r["sim"] == "6tisch" and r.get("kpi"):
            out[(r["profile"], r["seed"])] = r["kpi"]
    return out


def sixtisch_runs(sub):
    """Per-seed 6TiSCH features of one submission (all profiles) from raw runs, PoC v3 parser."""
    a3, l_data = _module(SC)
    recs = sixtisch_records(sub) if RULE == "v2" else None
    out = {}
    for pr in PROFILES:
        L = []
        for s in SRC_SEEDS:
            d = os.path.join(RESULTS, "runs", SC["id"], sub, "6tisch", pr, "seed_%d" % s)
            p = a3.parse("6tisch", d)
            if p is None:
                continue
            r = a3.run_record("6tisch", p, l_data)
            net = r["net"]
            ntx = sum(v["n_tx"] for v in r["nodes"].values())
            rec = {k: float(net[k]) for k in ("pdr_net", "pdr", "lat_s", "dc", "ctrl_rate", "rho_eff")}
            rec["retx"] = float(np.nanmean([v["retx"] for v in r["nodes"].values()]))
            rec["drop_rate"] = sum(net["drops"].values()) / ntx if ntx else 0.0
            rec["seed"] = s
            if RULE == "v2":
                k = recs[(pr, s)]
                assert abs(k["pdr_net"] - rec["pdr_net"]) < 1e-12, (sub, pr, s)   # same run as the harness record
                rec["collapse"] = int(k["state"] != "healthy")
            else:
                rec["collapse"] = v4.mode_primary(rec)
            L.append(rec)
        out[pr] = L
    return out


def cooja_runs(sub):
    out = {pr: [] for pr in PROFILES}
    for line in open(os.path.join(RESULTS, SC["id"], sub, "runs.jsonl")):
        r = json.loads(line)
        if r["sim"] == "cooja" and r.get("kpi") and r["seed"] in COOJA_SEEDS:
            k = dict(r["kpi"], seed=r["seed"])
            k["collapse"] = int(k["state"] != "healthy") if RULE == "v2" else k.get("collapse_v1", k["collapse"])
            out[r["profile"]].append(k)
    return out


# ------------------------------------------------------------------ M1: V4 transfer
def train_index(R):
    """Feature standardization of the V4 6TiSCH index (Minimal, 4 regimes), reproduced from v4.index()."""
    F = v4.source_features(R, "6tisch")
    rho = np.array([v4.RHO[rg] for rg in v4.REGIMES])
    st, Z = {}, []
    for k in FEATS:
        v = np.array([F[rg][k] for rg in v4.REGIMES])
        sgn = float(np.sign(np.corrcoef(v, rho)[0, 1]) or 1.0)
        st[k] = {"mu": float(v.mean()), "sd": float(v.std()), "sign": sgn}
        Z.append(sgn * (v - v.mean()) / v.std())
    c = np.mean(Z, 0)
    st["_c"] = {"mu": float(c.mean()), "sd": float(c.std())}
    c_of = dict(zip(v4.REGIMES, (c - c.mean()) / c.std()))
    ref, _ = v4.index(R, "6tisch")
    assert all(abs(c_of[rg] - ref[rg]) < 1e-9 for rg in v4.REGIMES), "index reproduction failed"
    return st, c_of


def c_new(st, feats):
    z = np.mean([st[k]["sign"] * (feats[k] - st[k]["mu"]) / st[k]["sd"] for k in FEATS])
    return float((z - st["_c"]["mu"]) / st["_c"]["sd"])


def cell_features(runs):
    f = {k: float(np.nanmean([d[k] for d in runs])) for k in FEATS if k != "src_collapse"}
    f["src_collapse"] = float(np.mean([d["collapse"] for d in runs]))
    return f


def m1_predict(train, c_of, c, metric, seed):
    rng = np.random.default_rng(seed)
    S, Sk, P = v4.predictive(train, c_of, c, metric, rng)
    return S, Sk, P


def qd(x):
    return [float(v) for v in np.quantile(x, QS)]


# ------------------------------------------------------------------ M2: cross-scheduler healthy calibration
def healthy_vals(runs, metric):
    h = [d[metric] for d in runs if not d["collapse"] and d[metric] is not None and np.isfinite(d[metric])]
    return h if h else [d[metric] for d in runs if d[metric] is not None]


def fit_cal(cells, metric, rng):
    """cells: list of (x_src_median, [cooja healthy values]). Returns bootstrap (a,b) draws and residual pool."""
    T, _ = v4.TR[metric]
    X = np.array([T(np.array(x)) for x, ys in cells for _ in ys], float)
    Y = np.concatenate([T(np.array(ys, float)) for _, ys in cells])
    G = np.concatenate([[i] * len(ys) for i, (_, ys) in enumerate(cells)])
    a, b, res = v4.fit_ridge1(X, Y, lam=1e-6)
    AB = []
    for _ in range(B_CAL):        # cluster bootstrap over (scheduler, profile) cells
        pick = rng.integers(0, len(cells), len(cells))
        idx = np.concatenate([np.where(G == g)[0] for g in pick])
        aa, bb, _ = v4.fit_ridge1(X[idx], Y[idx], lam=1e-6)
        AB.append((aa, bb))
    return {"a": float(a), "b": float(b), "ab": [[float(u), float(v)] for u, v in AB],
            "res": [float(r) for r in res], "x_range": [float(X.min()), float(X.max())]}


def cal_samples(cal, x, metric, rng, n=4000):
    T, Ti = v4.TR[metric]
    ab = np.array(cal["ab"])[rng.integers(0, len(cal["ab"]), n)]
    return Ti(ab[:, 0] + ab[:, 1] * T(np.array(x)) + rng.choice(np.array(cal["res"]), n))


# ------------------------------------------------------------------ scoring
def score(S, obs):
    obs = np.array([o for o in obs if o is not None and np.isfinite(o)], float)
    lo, hi = np.quantile(S, [0.025, 0.975])
    return {"cov": float(np.mean((obs >= lo) & (obs <= hi))), "pi": [float(lo), float(hi)],
            "med_pred": float(np.median(S)), "med_obs": float(np.median(obs)),
            "crps": float(np.mean([v4.crps(S, y) for y in obs]))}


def mixture(p_draws, Sh, Sc, rng, n=4000):
    p = rng.choice(p_draws, n)
    m = rng.random(n) < p
    return np.where(m, rng.choice(Sc, n), rng.choice(Sh, n))


def apply_rule(R):
    """v2: attach the v2 verdict of each pilot_v3 training run (v2_training_states.csv) and make v4.mode_primary
    return it, so the V4 collapse model and the 6TiSCH index feature src_collapse use the v2 rule."""
    if RULE != "v2":
        return
    st = {(r["sim"], r["regime"], int(r["seed"])): int(r["collapse_v2"])
          for r in csv.DictReader(open(os.path.join(HERE, "v2_training_states.csv")))}
    for (sim, rg), L in R.items():
        if sim in ("cooja", "6tisch"):
            for d in L:
                d["_collapse_v2"] = st[(sim, rg, d["seed"])]
    orig = v4.mode_primary
    v4.mode_primary = lambda d: d["_collapse_v2"] if "_collapse_v2" in d else orig(d)


def seed_range(txt):
    lo, _, hi = txt.partition("-")
    return list(range(int(lo), int(hi or lo) + 1))


def main():
    global OUT, RULE, RESULTS, SRC_SEEDS, COOJA_SEEDS, CASE_SUBS
    ap = argparse.ArgumentParser()
    ap.add_argument("--rule", choices=["v1", "v2"], default="v2", help="collapse rule (v2 = docs/METRIC_REVISION_V1_5.md)")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--results-dir", default=RESULTS, help="benchmark results tree with runs.jsonl and raw 6TiSCH runs")
    ap.add_argument("--src-seeds", type=seed_range, help="6TiSCH seeds, e.g. 3001-3030 (default: scenario list)")
    ap.add_argument("--cooja-seeds", type=seed_range, help="Cooja seeds, e.g. 3001-3030 (default: scenario list)")
    ap.add_argument("--skip-msf", action="store_true", help="leave out the MSF case study (no raw MSF runs needed)")
    a = ap.parse_args()
    RULE, OUT, RESULTS = a.rule, a.out, a.results_dir
    SRC_SEEDS = a.src_seeds or SRC_SEEDS
    COOJA_SEEDS = a.cooja_seeds or COOJA_SEEDS
    if a.skip_msf:
        CASE_SUBS = []
    os.makedirs(OUT, exist_ok=True)
    R = v4.load()
    apply_rule(R)
    modes = {(rg, i): v4.mode_primary(d) for rg in v4.REGIMES for i, d in enumerate(R[("cooja", rg)])}
    train = [(g, d, modes[(g, i)]) for g in v4.REGIMES for i, d in enumerate(R[("cooja", g)])]
    st, c_of = train_index(R)
    c_train = [c_of[rg] for rg in v4.REGIMES]

    src = {s: sixtisch_runs(s) for s in BENCH_SUBS + CASE_SUBS}
    coo = {s: cooja_runs(s) for s in BENCH_SUBS}
    rng = np.random.default_rng(0)

    # ---- M2 calibration data: per (scheduler, profile) cell
    # a cell without any healthy Cooja run has no healthy-mode target: healthy_vals() would fall back to its collapsed
    # runs and put them into the healthy-mode fit, so such cells are left out (v2: Minimal R3_heavy, 0/10 healthy;
    # under v1 every cell has at least one healthy Cooja run, so v1 results are unchanged)
    no_healthy = [(s, pr) for s in BENCH_SUBS for pr in PROFILES if not any(not d["collapse"] for d in coo[s][pr])]
    cal_cells = {m: {(s, pr): (float(np.median(healthy_vals(src[s][pr], m))), healthy_vals(coo[s][pr], m))
                     for s in BENCH_SUBS for pr in PROFILES if (s, pr) not in no_healthy} for m in METRICS}

    res = {"rule": RULE, "cal_cells_without_healthy_cooja": ["%s/%s" % x for x in no_healthy], "c_train": dict(c_of), "index_stats": st, "cells": {}, "loso": {}, "msf": {}}
    for s in BENCH_SUBS + CASE_SUBS:
        for pr in PROFILES:
            runs = src[s][pr]
            f = cell_features(runs)
            c = c_new(st, f)
            cell = {"n_src": len(runs), "features": f, "c": c,
                    "z": {k: st[k]["sign"] * (f[k] - st[k]["mu"]) / st[k]["sd"] for k in FEATS},
                    "extrapolation": not (min(c_train) <= c <= max(c_train)), "m1": {}, "m2": {}, "naive": {}}
            # M1 for each metric
            P_ref, Sc_by = None, {}
            for j, m in enumerate(METRICS):
                S, Sk, P = m1_predict(train, c_of, c, m, seed=zlib.crc32(("%s/%s/%s" % (s, pr, m)).encode()))
                P_ref = P if P_ref is None else P_ref
                Sc_by[m] = Sk[1]
                cell["m1"][m] = {"mix_q": qd(S), "healthy_q": qd(Sk[0]),
                                 "collapse_q": qd(Sk[1]) if Sk[1] is not None else None, "_S": S}
            cell["p_collapse"] = {"mean": float(P_ref.mean()), "ci95": qd(P_ref)[0::4]}
            cell["src_median"] = {m: float(np.median(healthy_vals(runs, m))) for m in METRICS}
            cell["src_n_healthy"] = int(sum(not d["collapse"] for d in runs))   # 0: src_median is taken over all runs
            # M2: LOSO calibration for benchmark schedulers; full fit for MSF
            for m in METRICS:
                tr = [v for (ss, _), v in cal_cells[m].items() if ss != s]
                cal = fit_cal(tr, m, np.random.default_rng(1))
                Sh = cal_samples(cal, cell["src_median"][m], m, rng)
                Smix = mixture(P_ref, Sh, Sc_by[m] if Sc_by[m] is not None else Sh, rng)
                T, _ = v4.TR[m]
                xt = float(T(np.array(cell["src_median"][m])))
                cell["m2"][m] = {"healthy_q": qd(Sh), "mix_q": qd(Smix), "_S": Smix,
                                 "x_extrap": not (cal["x_range"][0] <= xt <= cal["x_range"][1])}
                # naive identity: the 6TiSCH run values themselves as the Cooja predictive distribution
                cell["naive"][m] = {"_S": np.array([d[m] for d in runs], float)}
            if s in coo:
                obs = coo[s][pr]
                k = int(sum(d["collapse"] for d in obs))
                cell["cooja"] = {"n": len(obs), "k": k, "median": {m: float(np.median([d[m] for d in obs if d[m] is not None]))
                                                                    for m in METRICS}}
                cell["brier"] = float(np.mean([(cell["p_collapse"]["mean"] - d["collapse"]) ** 2 for d in obs]))
                for meth in ("m1", "m2", "naive"):
                    for m in METRICS:
                        cell[meth][m]["score"] = score(cell[meth][m]["_S"], [d[m] for d in obs])
            for meth in ("m1", "m2", "naive"):
                for m in METRICS:
                    cell[meth][m].pop("_S")
            res["cells"]["%s/%s" % (s, pr)] = cell
            print("%-17s %-9s c=%+6.2f p=%.2f%s" % (s, pr, c, cell["p_collapse"]["mean"],
                  "" if s not in coo else "  cooja k=%d/%d" % (cell["cooja"]["k"], cell["cooja"]["n"])), flush=True)

    # ---- aggregate accuracy per scheduler and method (held-out schedulers only for the headline)
    agg = {}
    for s in BENCH_SUBS:
        a = {}
        for meth in ("m1", "m2", "naive"):
            a[meth] = {m: {"cov": float(np.mean([res["cells"]["%s/%s" % (s, pr)][meth][m]["score"]["cov"] for pr in PROFILES])),
                           "crps": float(np.mean([res["cells"]["%s/%s" % (s, pr)][meth][m]["score"]["crps"] for pr in PROFILES])),
                           "rel_err_median": float(np.mean([abs(res["cells"]["%s/%s" % (s, pr)][meth][m]["score"]["med_pred"] /
                                                                res["cells"]["%s/%s" % (s, pr)][meth][m]["score"]["med_obs"] - 1)
                                                            for pr in PROFILES]))} for m in METRICS}
            a[meth]["cspa"] = float(np.mean([a[meth][m]["cov"] for m in METRICS]))
        a["p_abs_err"] = float(np.mean([abs(res["cells"]["%s/%s" % (s, pr)]["p_collapse"]["mean"] -
                                            res["cells"]["%s/%s" % (s, pr)]["cooja"]["k"] /
                                            res["cells"]["%s/%s" % (s, pr)]["cooja"]["n"]) for pr in PROFILES]))
        a["brier"] = float(np.mean([res["cells"]["%s/%s" % (s, pr)]["brier"] for pr in PROFILES]))
        agg[s] = a
    res["agg"] = agg
    res["cal_full"] = {m: {k: v for k, v in fit_cal(list(cal_cells[m].values()), m, np.random.default_rng(2)).items()
                           if k in ("a", "b", "x_range")} for m in METRICS}
    for m in METRICS:
        ab = np.array(fit_cal(list(cal_cells[m].values()), m, np.random.default_rng(2))["ab"])
        res["cal_full"][m]["b_ci95"] = [float(np.quantile(ab[:, 1], 0.025)), float(np.quantile(ab[:, 1], 0.975))]

    # ---- translator model for the web page (M2 fitted on all five schedulers + M1 grids)
    cgrid = [round(x, 2) for x in np.arange(-6.0, 4.01, 0.25)]
    tm = {"scenario": SC["id"], "rule": RULE, "feats": FEATS, "index_stats": st, "c_train_range": [min(c_train), max(c_train)],
          "transform": {"pdr": "logit", "dc": "logit", "lat_s": "log", "ctrl_rate": "log"},
          "cal": {m: fit_cal(list(cal_cells[m].values()), m, np.random.default_rng(2)) for m in METRICS},
          "cgrid": cgrid, "p_draws": [], "collapse_draws": {m: [] for m in METRICS}}
    for c in cgrid:
        g = np.random.default_rng(3)
        _, Sk, P = v4.predictive(train, c_of, c, "pdr", g)
        tm["p_draws"].append([round(float(v), 4) for v in np.quantile(P, np.linspace(0.01, 0.99, 25))])
        for m in METRICS:
            _, Sk, _ = v4.predictive(train, c_of, c, m, np.random.default_rng(4))
            tm["collapse_draws"][m].append([round(float(v), 5) for v in np.quantile(Sk[1], np.linspace(0.01, 0.99, 25))])
    for m in METRICS:
        cal = tm["cal"][m]
        cal["ab"] = [[round(u, 5), round(v, 5)] for u, v in cal["ab"][:200]]
        cal["res"] = [round(r, 5) for r in cal["res"]]
    json.dump(tm, open(os.path.join(OUT, "translator_model.json"), "w"))
    json.dump(res, open(os.path.join(OUT, "case_studies.json"), "w"), indent=1)
    write_tables(res)
    print(open(os.path.join(OUT, "tables.md")).read())


NAMES = {"pdr": "PDR", "lat_s": "Latency [s]", "dc": "Duty cycle", "ctrl_rate": "Control [/node/min]"}
PCT = {"pdr", "dc"}


def fv(v, m, d=None):
    if m in PCT:
        return "%.*f%%" % (d if d is not None else 1, 100 * v)
    return "%.*f" % (d if d is not None else 2, v)


def write_tables(res):
    C = res["cells"]
    L = ["### Table CS-1 — 6TiSCH source features, congestion index c, predicted P_collapse (M1) and Cooja outcome", "",
         "Training range of c (Minimal, R1–R4): [%.2f, %.2f]." % (min(res["c_train"].values()), max(res["c_train"].values())), "",
         "| Scheduler | Profile | retx | ctrl [/node/min] | ρ_eff | drop rate | 6TiSCH collapse | c | outside training range | P̂_collapse [95% CI] | Cooja collapse |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, c in C.items():
        s, pr = key.split("/")
        f = c["features"]
        L.append("| %s | %s | %.3f | %.2f | %.3f | %.4f | %d/%d | %+.2f | %s | %.2f [%.2f, %.2f] | %s |" % (
            s, pr, f["retx"], f["ctrl_rate"], f["rho_eff"], f["drop_rate"], round(f["src_collapse"] * c["n_src"]), c["n_src"],
            c["c"], "yes" if c["extrapolation"] else "no", c["p_collapse"]["mean"], *c["p_collapse"]["ci95"],
            "%d/%d" % (c["cooja"]["k"], c["cooja"]["n"]) if "cooja" in c else "— (no Cooja MSF)"))
    L += ["", "### Table CS-1b — Per-feature z (sign·(x−μ)/σ with Minimal training μ, σ); c ∝ mean of z", "",
          "| Scheduler | Profile | " + " | ".join(FEATS) + " |", "|---|---|" + "---|" * len(FEATS)]
    for key, c in C.items():
        if key.endswith("R1_light") or key.startswith("msf"):
            L.append("| %s | %s | %s |" % (*key.split("/"), " | ".join("%+.1f" % c["z"][k] for k in FEATS)))
    L += ["", "### Table CS-5 — M2 calibration on all five schedulers: T(Cooja healthy) = a + b·T(6TiSCH healthy median)", "",
          "| Metric | transform | a | b [95% cluster-bootstrap CI] | 6TiSCH x range (original units) |", "|---|---|---|---|---|"]
    for m, v in res["cal_full"].items():
        Ti = v4.TR[m][1]
        L.append("| %s | %s | %.3f | %.3f [%.3f, %.3f] | %s – %s |" % (NAMES[m], "logit" if m in PCT else "log", v["a"], v["b"],
                 *v["b_ci95"], fv(float(Ti(np.array(v["x_range"][0]))), m), fv(float(Ti(np.array(v["x_range"][1]))), m)))
    L += ["", "### Table CS-2 — Case A: MSF, predicted Cooja distribution (median [95% PI])", "",
          "| Variant / profile | Metric | 6TiSCH MSF healthy median | M1 healthy mode | M1 mixture | M2 healthy mode | M2 mixture |",
          "|---|---|---|---|---|---|---|"]
    for sub in CASE_SUBS:
      for pr in PROFILES:
        c = C["%s/%s" % (sub, pr)]
        for m in METRICS:
            q = lambda x: "%s [%s, %s]" % (fv(x[2], m), fv(x[0], m), fv(x[4], m))
            L.append("| %s | %s | %s | %s | %s | %s%s | %s |" % (
                sub + " " + pr, NAMES[m], fv(c["src_median"][m], m), q(c["m1"][m]["healthy_q"]), q(c["m1"][m]["mix_q"]),
                q(c["m2"][m]["healthy_q"]), " ⚠ x outside calibration range" if c["m2"][m]["x_extrap"] else "",
                q(c["m2"][m]["mix_q"])))
    L += ["", "### Table CS-3 — Cross-simulator prediction accuracy (6TiSCH → Cooja), per scheduler", "",
          "CSPA = share of Cooja runs inside the 95% predictive interval, averaged over PDR, latency, DC, control "
          "(nominal 0.95). Rel. err = |predicted median / observed Cooja median − 1|, mean over profiles. "
          "Minimal is in-sample for M1 (its training data); M2 is leave-one-scheduler-out for every row.", "",
          "| Scheduler | Method | CSPA | PDR cov | Lat cov | DC cov | Ctrl cov | Lat rel. err | DC rel. err | Ctrl rel. err | |P̂−p| | Brier |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    lab = {"m1": "M1 V4 transfer", "m2": "M2 V4-C1 + calibration (LOSO)", "naive": "Naive (6TiSCH runs as-is)"}
    for s, a in res["agg"].items():
        for meth in ("m1", "m2", "naive"):
            x = a[meth]
            L.append("| %s | %s | **%.2f** | %.2f | %.2f | %.2f | %.2f | %.0f%% | %.0f%% | %.0f%% | %s | %s |" % (
                s, lab[meth], x["cspa"], *[x[m]["cov"] for m in METRICS],
                *[100 * x[m]["rel_err_median"] for m in ("lat_s", "dc", "ctrl_rate")],
                "%.2f" % a["p_abs_err"] if meth != "naive" else "—", "%.3f" % a["brier"] if meth != "naive" else "—"))
    L += ["", "### Table CS-4 — Case B: Orchestra link-based (ALICE-inspired), per profile (median [95% PI] vs Cooja median)", "",
          "| Profile | Metric | 6TiSCH median | M1 prediction | M2 prediction (LOSO) | Cooja observed median | M1 cov | M2 cov |",
          "|---|---|---|---|---|---|---|---|"]
    for pr in PROFILES:
        c = C["orchestra_link/%s" % pr]
        for m in METRICS:
            q = lambda x: "%s [%s, %s]" % (fv(x[2], m), fv(x[0], m), fv(x[4], m))
            L.append("| %s | %s | %s | %s | %s | %s | %.0f%% | %.0f%% |" % (
                pr, NAMES[m], fv(c["src_median"][m], m), q(c["m1"][m]["mix_q"]), q(c["m2"][m]["mix_q"]),
                fv(c["cooja"]["median"][m], m), 100 * c["m1"][m]["score"]["cov"], 100 * c["m2"][m]["score"]["cov"]))
    open(os.path.join(OUT, "tables.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
