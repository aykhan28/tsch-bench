#!/usr/bin/env python3
"""v1.2 generalization analysis: ranking/CSCS consistency across topologies and zero-shot out-of-topology M2.

  python3 benchmark/scenarios/generalization/analyze_generalization.py

Inputs: benchmark/results/<scenario>/<submission>/{runs.jsonl, scores.json} for tree16_v3 (v1.0, 10 seeds) and
the three generalization topologies (5 seeds, R1_light and R3_heavy); raw 6TiSCH runs for the V4 index features.
Model: the M2 calibration and the V4 collapse grid exactly as frozen in
benchmark/case_studies/results/translator_model.json (fitted on tree16_v3 only). Nothing is refitted here; the
collapse rule (v1 or v2) is the one stored in translator_model.json ("rule", v1 if absent).
Outputs: benchmark/results/generalization/{generalization.json, tables.md}, docs/figures/fig8_multi_topology_generalization.png
"""
import json
import os
import sys

import numpy as np
from scipy.stats import kendalltau, spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, "..", ".."))
WS = os.path.dirname(BENCH)
sys.path.insert(0, BENCH)
sys.path.insert(0, os.path.join(WS, "scripts"))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
from adapters.base import scenario_path                     # noqa: E402
from harness.kpi import _module                              # noqa: E402
from leaderboard.build_leaderboard import rows_from           # noqa: E402

OUT = os.path.join(BENCH, "results", "generalization")
FIG = os.path.join(WS, "docs", "figures", "fig8_multi_topology_generalization.png")
TOPOS = ["t_small_10n", "t_dense_24n", "t_deep_20n"]
REF = "tree16_v3"
TLAB = {"tree16_v3": "tree16 (16n, 4 hop)", "t_small_10n": "T_small_10n", "t_dense_24n": "T_dense_24n", "t_deep_20n": "T_deep_20n"}
SUBS = ["dedicated_static", "orchestra", "minimal"]
SLAB = {"dedicated_static": "Static control (ref.)", "orchestra": "Orchestra RB (rpl_ns)", "minimal": "6TiSCH Minimal"}
PROFILES = ["R1_light", "R3_heavy"]
METRICS = ["pdr", "lat_s", "dc", "ctrl_rate"]
MNAME = {"pdr": "PDR", "lat_s": "Latency", "dc": "Duty cycle", "ctrl_rate": "Control"}
TRF = {"logit": (lambda y: np.log(np.clip(y, 1e-4, 1 - 1e-4) / (1 - np.clip(y, 1e-4, 1 - 1e-4))), lambda z: 1 / (1 + np.exp(-z))),
       "log": (lambda y: np.log(np.maximum(y, 1e-3)), np.exp)}
TM = json.load(open(os.path.join(BENCH, "case_studies", "results", "translator_model.json")))
GEN_SEEDS = json.load(open(scenario_path(TOPOS[0])))["seeds"]["list"]
RULE = TM.get("rule", "v1")     # the zero-shot part scores on the rule the frozen model was fitted on


def coll(d):
    """Collapse verdict of one run record (kpi dict) under RULE."""
    return int(d["state"] != "healthy") if RULE == "v2" else int(d["collapse_v1"])
N_MC = 4000


def runs(scen, sub):
    return [json.loads(l) for l in open(os.path.join(BENCH, "results", scen, sub, "runs.jsonl"))]


def scores(scen, sub):
    return json.load(open(os.path.join(BENCH, "results", scen, sub, "scores.json")))


def by(recs, sim, pr):
    return [dict(r["kpi"], seed=r["seed"]) for r in recs if r["sim"] == sim and r["profile"] == pr and r.get("kpi")]


def healthy(vals_runs, m):
    # healthy under the rule the M2 model in translator_model.json was fitted on
    h = [d[m] for d in vals_runs if not coll(d) and d.get(m) is not None and np.isfinite(d[m])]
    return h if h else [d[m] for d in vals_runs if d.get(m) is not None]


def jeffreys(k, n):
    from scipy.stats import beta
    return [0.0 if k == 0 else float(beta.ppf(0.025, k + 0.5, n - k + 0.5)),
            1.0 if k == n else float(beta.ppf(0.975, k + 0.5, n - k + 0.5))]


# ------------------------------------------------------------- V4 index features (6TiSCH raw runs)
def index_features(scen, sub, pr):
    sc = json.load(open(scenario_path(scen)))
    a3, l_data = _module(sc)
    kp = {r["seed"]: r["kpi"] for r in runs(scen, sub) if r["sim"] == "6tisch" and r["profile"] == pr and r.get("kpi")}
    F = []
    for s in sc["seeds"]["list"]:
        d = os.path.join(BENCH, "results", "runs", scen, sub, "6tisch", pr, "seed_%d" % s)
        p = a3.parse("6tisch", d)
        if p is None:
            continue
        r = a3.run_record("6tisch", p, l_data)
        ntx = sum(v["n_tx"] for v in r["nodes"].values())
        net = r["net"]
        if RULE == "v2":
            assert abs(kp[s]["pdr_net"] - net["pdr_net"]) < 1e-12, (scen, sub, pr, s)
            src_c = coll(kp[s])
        else:
            src_c = int(net["pdr_net"] < 0.95 or not np.isfinite(net["lat_s"]) or net["lat_s"] > 10)
        F.append({"retx": float(np.nanmean([v["retx"] for v in r["nodes"].values()])), "ctrl_rate": float(net["ctrl_rate"]),
                  "rho_eff": float(net["rho_eff"]), "drop_rate": sum(net["drops"].values()) / ntx if ntx else 0.0,
                  "src_collapse": src_c})
    return {k: float(np.mean([f[k] for f in F])) for k in TM["feats"]}


def c_index(f):
    st = TM["index_stats"]
    z = np.mean([st[k]["sign"] * (f[k] - st[k]["mu"]) / st[k]["sd"] for k in TM["feats"]])
    return float((z - st["_c"]["mu"]) / st["_c"]["sd"])


# ------------------------------------------------------------- frozen M2 + V4-C1 prediction
def predict(x_src, c, rng):
    G = np.array(TM["cgrid"])
    gi = int(np.argmin(np.abs(G - np.clip(c, G[0], G[-1]))))
    P = rng.choice(np.array(TM["p_draws"][gi]), N_MC)
    out = {"p_mean": float(P.mean()), "grid_c": float(G[gi]), "m": {}}
    for m in METRICS:
        cal = TM["cal"][m]
        T, Ti = TRF[TM["transform"][m]]
        ab = np.array(cal["ab"])[rng.integers(0, len(cal["ab"]), N_MC)]
        Sh = Ti(ab[:, 0] + ab[:, 1] * T(np.array(x_src[m])) + rng.choice(np.array(cal["res"]), N_MC))
        Sc = rng.choice(np.array(TM["collapse_draws"][m][gi]), N_MC)
        Sm = np.where(rng.random(N_MC) < P, Sc, Sh)
        xt = float(T(np.array(x_src[m])))
        out["m"][m] = {"Sh": Sh, "Sm": Sm, "x_extrap": not (cal["x_range"][0] <= xt <= cal["x_range"][1])}
    return out


def cov(S, obs):
    obs = np.array([o for o in obs if o is not None and np.isfinite(o)], float)
    if not len(obs):
        return None, None
    lo, hi = np.quantile(S, [0.025, 0.975])
    return float(np.mean((obs >= lo) & (obs <= hi))), [float(lo), float(hi)]


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(0)
    res = {"ranking": {}, "cscs": [], "m2": [], "collapse": {}}
    # ---------------- ranks (official rule, per scenario and profile, restricted to the three schedulers)
    for scen in [REF] + TOPOS:
        # the static control reference is not ranked on the leaderboard; here it is kept in the order so that the
        # consistency check still compares three schedulers (tables say "order incl. control")
        rows = rows_from([dict(scores(scen, s), reference=False) for s in SUBS])
        for r in rows:
            if r["profile"] not in PROFILES:
                continue
            c = r["sims"]["cooja"]
            res["ranking"].setdefault(scen, {}).setdefault(r["profile"], {})[r["submission"]] = {
                "rank": r["rank"], "k": c["k"], "n": c["n"], "p": c["p"], "ci": c["ci"],
                "healthy_pdr_net": (c["healthy"]["pdr_net"] or {}).get("median"),
                "healthy_pdr_offered": (c["healthy"]["pdr_offered"] or {}).get("median"),
                "k_nf": c["k_nf"],
                "healthy_lat": (c["healthy"]["lat_s"] or {}).get("median"),
                "healthy_dc": (c["healthy"]["dc"] or {}).get("median"),
                "collapse_pdr_net": (c["collapse"]["pdr_net"] or {}).get("median"),
                "collapse_pdr_offered": (c["collapse"]["pdr_offered"] or {}).get("median"),
                "collapse_lat": (c["collapse"]["lat_s"] or {}).get("median"),
                "src_k": {s: r["sims"][s]["k"] for s in ("6tisch", "tschsim")},
                "cscs": {s: (r["cscs"][s] or {}).get("cscs") for s in ("6tisch", "tschsim")},
                "cscs_ci": {s: (r["cscs"][s] or {}).get("ci90_boot") for s in ("6tisch", "tschsim")}}
    ref_order = {pr: [s for s in sorted(SUBS, key=lambda s: res["ranking"][REF][pr][s]["rank"])] for pr in PROFILES}
    cons = {}
    for scen in TOPOS:
        for pr in PROFILES:
            a = [res["ranking"][REF][pr][s]["rank"] for s in SUBS]
            b = [res["ranking"][scen][pr][s]["rank"] for s in SUBS]
            tau = kendalltau(a, b).statistic
            order = sorted(SUBS, key=lambda s: res["ranking"][scen][pr][s]["rank"])
            ties = len(set(b)) < len(b)
            cons["%s/%s" % (scen, pr)] = {"kendall_tau": float(tau), "same_order": (not ties) and order == ref_order[pr],
                                          "ties": ties, "ranks": dict(zip(SUBS, b)), "order": order,
                                          "top1_same": b[SUBS.index(ref_order[pr][0])] == 1 and b.count(1) == 1}
    res["rank_consistency"] = {"ref_order": ref_order, "cells": cons}
    # ---------------- CSCS: tree16 vs new topologies (same scheduler, profile, source simulator)
    pairs = []
    for scen in TOPOS:
        for pr in PROFILES:
            for s in SUBS:
                for sim in ("6tisch", "tschsim"):
                    x, y = res["ranking"][REF][pr][s]["cscs"][sim], res["ranking"][scen][pr][s]["cscs"][sim]
                    if x is not None and y is not None:
                        pairs.append({"scenario": scen, "profile": pr, "submission": s, "sim": sim, "ref": x, "new": y,
                                      "ci_new": res["ranking"][scen][pr][s]["cscs_ci"][sim]})
    res["cscs"] = pairs
    X, Y = np.array([p["ref"] for p in pairs]), np.array([p["new"] for p in pairs])
    res["cscs_summary"] = {"n": len(pairs), "spearman": float(spearmanr(X, Y).statistic), "mean_abs_diff": float(np.mean(np.abs(Y - X))),
                           "mean_diff": float(np.mean(Y - X))}
    # does the per-cell scheduler order by CSCS survive? (within topology/profile/sim)
    keep = []
    for scen in TOPOS:
        for pr in PROFILES:
            for sim in ("6tisch", "tschsim"):
                a = [res["ranking"][REF][pr][s]["cscs"][sim] for s in SUBS]
                b = [res["ranking"][scen][pr][s]["cscs"][sim] for s in SUBS]
                keep.append({"scenario": scen, "profile": pr, "sim": sim, "tau": float(kendalltau(a, b).statistic),
                             "argmax_same": int(np.argmax(a)) == int(np.argmax(b)), "argmin_same": int(np.argmin(a)) == int(np.argmin(b))})
    res["cscs_order"] = keep
    # ---------------- zero-shot M2 (+ V4-C1), and naive baseline
    for scen in TOPOS:
        for s in SUBS:
            R = runs(scen, s)
            for pr in PROFILES:
                src, coo = by(R, "6tisch", pr), by(R, "cooja", pr)
                x = {m: float(np.median(healthy(src, m))) for m in METRICS}
                f = index_features(scen, s, pr)
                c = c_index(f)
                pd = predict(x, c, rng)
                k = sum(coll(d) for d in coo)   # same rule as the frozen model
                rec = {"scenario": scen, "submission": s, "profile": pr, "c": c, "features": f,
                       "c_extrap": not (TM["c_train_range"][0] <= c <= TM["c_train_range"][1]),
                       "p_pred": pd["p_mean"], "k": int(k), "n": len(coo), "metrics": {}}
                for m in METRICS:
                    hobs = [d[m] for d in coo if not coll(d)]
                    aobs = [d[m] for d in coo]
                    ch, pih = cov(pd["m"][m]["Sh"], hobs)
                    ca, pia = cov(pd["m"][m]["Sm"], aobs)
                    cn, _ = cov(np.array([d[m] for d in src], float), aobs)
                    hm = float(np.median(hobs)) if hobs else None
                    rec["metrics"][m] = {
                        "x_src": x[m], "x_extrap": pd["m"][m]["x_extrap"],
                        "healthy_cov": ch, "healthy_pi": pih, "healthy_pred_med": float(np.median(pd["m"][m]["Sh"])),
                        "healthy_obs_med": hm,
                        "healthy_rel_err": None if not hm else float(abs(np.median(pd["m"][m]["Sh"]) / hm - 1)),
                        "naive_rel_err": None if not hm else float(abs(x[m] / hm - 1)),
                        "mix_cov": ca, "mix_pi": pia, "naive_cov": cn}
                res["m2"].append(rec)
                print("%-12s %-16s %-8s c=%+6.2f p̂=%.2f cooja %d/%d | healthy cov %s" % (
                    scen, s, pr, c, pd["p_mean"], k, len(coo),
                    " ".join("%s=%s" % (m, "—" if rec["metrics"][m]["healthy_cov"] is None else "%.2f" % rec["metrics"][m]["healthy_cov"])
                             for m in METRICS)), flush=True)
    # aggregates
    def agg(recs, key):
        v = [r["metrics"][m][key] for r in recs for m in METRICS if r["metrics"][m][key] is not None]
        return float(np.mean(v)) if v else None
    A = {}
    for scen in TOPOS + ["all"]:
        rs = [r for r in res["m2"] if scen == "all" or r["scenario"] == scen]
        A[scen] = {"cspa_healthy": agg(rs, "healthy_cov"), "cspa_mixture": agg(rs, "mix_cov"), "cspa_naive": agg(rs, "naive_cov"),
                   "per_metric": {m: {k2: float(np.mean([r["metrics"][m][k2] for r in rs if r["metrics"][m][k2] is not None]))
                                      if any(r["metrics"][m][k2] is not None for r in rs) else None
                                      for k2 in ("healthy_cov", "mix_cov", "naive_cov", "healthy_rel_err", "naive_rel_err")}
                                  for m in METRICS},
                   "p_abs_err": float(np.mean([abs(r["p_pred"] - r["k"] / r["n"]) for r in rs])),
                   "brier": float(np.mean([np.mean([(r["p_pred"] - y) ** 2 for y in [1] * r["k"] + [0] * (r["n"] - r["k"])]) for r in rs])),
                   "n_cells": len(rs), "n_c_extrap": sum(r["c_extrap"] for r in rs),
                   "n_cells_with_healthy": sum(1 for r in rs if r["metrics"]["pdr"]["healthy_cov"] is not None)}
    res["m2_agg"] = A
    json.dump(res, open(os.path.join(OUT, "generalization.json"), "w"), indent=1, default=float)
    write_tables(res)
    try:
        import matplotlib.pyplot  # noqa: F401
        figure(res)
    except ImportError:
        print("matplotlib.pyplot not available: %s not regenerated" % FIG)
    print(open(os.path.join(OUT, "tables.md")).read())


def pct(v, d=0):
    return "—" if v is None else "%.*f%%" % (d, 100 * v)


def write_tables(res):
    R = res["ranking"]
    L = ["Collapse counts use the v2 rule (v1.5: not formed, or PDR against the offered load < 0.90, or latency > 10 s; "
         "nf = not formed). The order includes the static control reference, which the leaderboard does not rank. " +
         ("Tables G-5 to G-7 (zero-shot M2) use the v2 rule too: the frozen tree16 M2 model was refitted on it "
          "(v1.6, docs/METRIC_REVISION_V1_6.md)." if RULE == "v2" else
          "Tables G-5 to G-7 (zero-shot M2) keep the v1 rule (PDR_net < 0.95 or latency > 10 s), because the frozen M2 model "
          "was fitted on it; see docs/METRIC_REVISION_V1_5.md."), "",
         "### Table G-1 — Order on the official key (Cooja, incl. control) and Cooja collapse k/n [Jeffreys 95% CI] per topology", "",
         "| Profile | Scheduler | " + " | ".join(TLAB[s] for s in [REF] + TOPOS) + " |", "|---|---|" + "---|" * 4]
    for pr in PROFILES:
        for s in SUBS:
            cells = []
            for scen in [REF] + TOPOS:
                x = R[scen][pr][s]
                cells.append("#%d · %d/%d%s [%.2f, %.2f]" % (x["rank"], x["k"], x["n"], " (%d nf)" % x["k_nf"] if x["k_nf"] else "", *x["ci"]))
            L.append("| %s | %s | %s |" % (pr, SLAB[s], " | ".join(cells)))
    L += ["", "### Table G-2 — Cooja healthy-mode medians (PDR against offered load · latency [s] · DC [%])", "",
          "| Profile | Scheduler | " + " | ".join(TLAB[s] for s in [REF] + TOPOS) + " |", "|---|---|" + "---|" * 4]
    for pr in PROFILES:
        for s in SUBS:
            cells = []
            for scen in [REF] + TOPOS:
                x = R[scen][pr][s]
                cells.append("—" if x["healthy_lat"] is None else "%.3f · %.2f · %.2f" % (x["healthy_pdr_offered"], x["healthy_lat"], 100 * x["healthy_dc"]))
            L.append("| %s | %s | %s |" % (pr, SLAB[s], " | ".join(cells)))
    L += ["", "### Table G-2b — Cooja medians of the runs that were not healthy (PDR against offered load · latency [s]); shown only where such runs exist", "",
          "| Profile | Scheduler | " + " | ".join(TLAB[s] for s in [REF] + TOPOS) + " |", "|---|---|" + "---|" * 4]
    for pr in PROFILES:
        for s in SUBS:
            L.append("| %s | %s | %s |" % (pr, SLAB[s], " | ".join("—" if R[t][pr][s]["collapse_pdr_offered"] is None else "%.3f · %s" % (
                R[t][pr][s]["collapse_pdr_offered"], "—" if R[t][pr][s]["collapse_lat"] is None else "%.2f" % R[t][pr][s]["collapse_lat"]) for t in [REF] + TOPOS)))
    L += ["", "### Table G-3 — Order consistency vs tree16_v3 (two schedulers + static control)", "",
          "| Topology | Profile | Order (1 → 3) | Same order as tree16 | Kendall τ-b |", "|---|---|---|---|---|"]
    for pr in PROFILES:
        L.append("| tree16_v3 | %s | %s | — | — |" % (pr, " > ".join(SLAB[s] for s in res["rank_consistency"]["ref_order"][pr])))
    for key, c in res["rank_consistency"]["cells"].items():
        scen, pr = key.split("/")
        od = " > ".join("%s (#%d)" % (SLAB[s], c["ranks"][s]) for s in c["order"])
        L.append("| %s | %s | %s | %s | %.2f |" % (TLAB[scen], pr, od, "yes" if c["same_order"] else
                                                    ("**tie** (official key equal)" if c["ties"] else "**no**"), c["kendall_tau"]))
    L += ["", "### Table G-4 — CSCS vs Cooja: tree16_v3 → new topology", "",
          "| Topology | Profile | Scheduler | 6TiSCH CSCS (tree16 → new [90% CI]) | TSCH-Sim CSCS (tree16 → new [90% CI]) |", "|---|---|---|---|---|"]
    for scen in TOPOS:
        for pr in PROFILES:
            for s in SUBS:
                cs = {p["sim"]: p for p in res["cscs"] if p["scenario"] == scen and p["profile"] == pr and p["submission"] == s}
                f = lambda sim: "—" if sim not in cs else "%.2f → **%.2f** [%.2f, %.2f]" % (cs[sim]["ref"], cs[sim]["new"], *cs[sim]["ci_new"])
                L.append("| %s | %s | %s | %s | %s |" % (TLAB[scen], pr, SLAB[s], f("6tisch"), f("tschsim")))
    S = res["cscs_summary"]
    L += ["", "CSCS pairs: n = %d; Spearman(tree16, new) = %.2f; mean |Δ| = %.3f; mean Δ (new − tree16) = %+.3f." % (
        S["n"], S["spearman"], S["mean_abs_diff"], S["mean_diff"]),
        "Scheduler order by CSCS within (topology, profile, simulator): argmax same in %d/%d, argmin same in %d/%d; mean Kendall τ = %.2f." % (
            sum(k["argmax_same"] for k in res["cscs_order"]), len(res["cscs_order"]),
            sum(k["argmin_same"] for k in res["cscs_order"]), len(res["cscs_order"]),
            np.nanmean([k["tau"] for k in res["cscs_order"]]))]
    L += ["", "### Table G-5 — Zero-shot out-of-topology M2 (frozen tree16 calibration, no refit)", "",
          "CSPA_healthy = share of Cooja healthy-mode runs inside the M2 healthy-mode 95% PI (mean over metrics and cells). "
          "CSPA_mixture = share of all Cooja runs inside the M2 + V4-C1 mixture 95% PI. Naive = 6TiSCH run values taken as the Cooja predictive distribution.", "",
          "| Topology | cells (with ≥1 healthy Cooja run) | CSPA healthy (M2) | CSPA mixture (M2 + V4-C1) | CSPA naive | |P̂−p| | Brier | cells with c outside training range |",
          "|---|---|---|---|---|---|---|---|"]
    for scen, a in res["m2_agg"].items():
        L.append("| %s | %d (%d) | **%.2f** | %.2f | %.2f | %.2f | %.3f | %d/%d |" % (
            TLAB.get(scen, "all three"), a["n_cells"], a["n_cells_with_healthy"], a["cspa_healthy"], a["cspa_mixture"], a["cspa_naive"], a["p_abs_err"], a["brier"],
            a["n_c_extrap"], a["n_cells"]))
    L += ["", "### Table G-6 — Zero-shot M2 per metric (all three topologies): coverage and median relative error (healthy mode)", "",
          "| Metric | healthy coverage M2 | mixture coverage | naive coverage | median rel. error M2 | median rel. error naive |", "|---|---|---|---|---|---|"]
    for m in METRICS:
        x = res["m2_agg"]["all"]["per_metric"][m]
        L.append("| %s | %.2f | %.2f | %.2f | %s | %s |" % (MNAME[m], x["healthy_cov"], x["mix_cov"], x["naive_cov"],
                                                            pct(x["healthy_rel_err"]), pct(x["naive_rel_err"])))
    L += ["", "### Table G-7 — Zero-shot M2 per cell (healthy mode): predicted median [95% PI] vs Cooja healthy median", "",
          "| Topology | Scheduler | Profile | c | P̂ / Cooja k/n | PDR | Latency [s] | DC | Control |", "|---|---|---|---|---|---|---|---|---|"]
    for r in res["m2"]:
        cells = []
        for m in METRICS:
            x = r["metrics"][m]
            if x["healthy_obs_med"] is None:
                cells.append("— (no healthy Cooja run)")
                continue
            f = (lambda v: "%.1f%%" % (100 * v)) if m in ("pdr", "dc") else (lambda v: "%.2f" % v)
            cells.append("%s [%s, %s] / **%s**%s" % (f(x["healthy_pred_med"]), f(x["healthy_pi"][0]), f(x["healthy_pi"][1]),
                                                    f(x["healthy_obs_med"]), " ⚠" if x["x_extrap"] else ""))
        L.append("| %s | %s | %s | %+.1f%s | %.2f / %d/%d | %s |" % (TLAB[r["scenario"]], SLAB[r["submission"]], r["profile"], r["c"],
                                                               " ⚠" if r["c_extrap"] else "", r["p_pred"], r["k"], r["n"], " | ".join(cells)))
    open(os.path.join(OUT, "tables.md"), "w").write("\n".join(L) + "\n")


def figure(res):
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from analyze_poc import style_axes
    INK, INK2 = "#1f1f1f", "#5c5c5c"
    C6, CT, CC, CN = "#f47230", "#6a4ce2", "#257de0", "#9a9a9a"
    fig = plt.figure(figsize=(16, 9.2))
    gs = fig.add_gridspec(2, 3, hspace=0.42, wspace=0.55, width_ratios=[1.25, 1, 1])
    # (a) Cooja collapse rate (colour) with official rank + k/n (text)
    ax = fig.add_subplot(gs[0, 0])
    topo = [REF] + TOPOS
    rowsk = [(pr, s) for pr in PROFILES for s in SUBS]
    M = np.array([[res["ranking"][t][pr][s]["p"] for t in topo] for pr, s in rowsk])
    cmap = LinearSegmentedColormap.from_list("b", ["#f2f7fd", "#9cc4f0", "#257de0", "#0d3f7a"])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i, (pr, s) in enumerate(rowsk):
        for j, t in enumerate(topo):
            x = res["ranking"][t][pr][s]
            ax.text(j, i, "#%d\n%d/%d" % (x["rank"], x["k"], x["n"]), ha="center", va="center", fontsize=8.5,
                    color="white" if x["p"] > 0.55 else INK)
    ax.set_xticks(range(4))
    ax.set_xticklabels([TLAB[t].replace(" (", "\n(") for t in topo], fontsize=8, color=INK)
    ax.set_yticks(range(len(rowsk)))
    ax.set_yticklabels(["%s · %s" % (pr.split("_")[0], SLAB[s]) for pr, s in rowsk], fontsize=8, color=INK)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.axhline(2.5, color="white", lw=3)
    ax.set_title("(a) Order incl. control (#) and Cooja collapse k/n, v2 rule\n(colour = P_collapse, 0 → 1)", fontsize=9.5, color=INK, loc="left")
    # (b) CSCS tree16 vs new
    ax = fig.add_subplot(gs[0, 1])
    style_axes(ax)
    mk = {"t_small_10n": "o", "t_dense_24n": "s", "t_deep_20n": "^"}
    for p in res["cscs"]:
        ax.scatter(p["ref"], p["new"], marker=mk[p["scenario"]], s=42, color=C6 if p["sim"] == "6tisch" else CT,
                   edgecolor="white", linewidth=0.8, zorder=3)
    ax.plot([0, 1], [0, 1], color=INK2, lw=0.8, ls="--", zorder=1)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("CSCS on tree16_v3", fontsize=8.5, color=INK2)
    ax.set_ylabel("CSCS on new topology", fontsize=8.5, color=INK2)
    S = res["cscs_summary"]
    ax.text(0.03, 0.95, "Spearman %.2f · mean |Δ| %.2f" % (S["spearman"], S["mean_abs_diff"]), fontsize=8, color=INK, va="top")
    ax.set_title("(b) Cross-simulator consistency (CSCS) vs Cooja", fontsize=9.5, color=INK, loc="left")
    from matplotlib.lines import Line2D
    h = [Line2D([], [], ls="", marker="o", color=C6, label="6TiSCH"), Line2D([], [], ls="", marker="o", color=CT, label="TSCH-Sim")]
    h += [Line2D([], [], ls="", marker=mk[t], color=INK2, mfc="none", label=TLAB[t]) for t in TOPOS]
    ax.legend(handles=h, fontsize=7.5, frameon=False, loc="lower right")
    # (c) rank consistency summary
    ax = fig.add_subplot(gs[0, 2])
    style_axes(ax)
    keys = list(res["rank_consistency"]["cells"])
    taus = [res["rank_consistency"]["cells"][k]["kendall_tau"] for k in keys]
    y = np.arange(len(keys))
    ax.hlines(y, 0, taus, color=CC, lw=2)
    ax.scatter(taus, y, color=CC, s=48, zorder=3, edgecolor="white")
    for yi, t in zip(y, taus):
        ax.text(t + (0.04 if t >= 0 else -0.04), yi, "%.2f" % t, va="center", ha="left" if t >= 0 else "right", fontsize=8, color=INK)
    ax.axvline(0, color=INK2, lw=0.8)
    ax.set_xlim(-1.2, 1.2)
    ax.set_yticks(y)
    ax.set_yticklabels(["%s · %s" % (TLAB[k.split("/")[0]], k.split("/")[1].split("_")[0]) for k in keys], fontsize=8, color=INK)
    ax.invert_yaxis()
    ax.set_xlabel("Kendall τ-b vs tree16_v3 order (1 = identical)", fontsize=8, color=INK2)
    for yi, k in zip(y, keys):
        if res["rank_consistency"]["cells"][k]["ties"]:
            ax.text(-1.15, yi, "tie #2=#2", va="center", fontsize=7.5, color=INK2)
    ax.set_title("(c) Ranking consistency across topologies", fontsize=9.5, color=INK, loc="left")
    # (d) zero-shot coverage per metric and topology
    ax = fig.add_subplot(gs[1, :2])
    style_axes(ax)
    groups = [(t, m) for t in TOPOS for m in METRICS]
    xs = np.arange(len(groups))
    w = 0.26
    for k, (key, col, lab) in enumerate([("healthy_cov", CC, "M2 healthy mode (frozen tree16 calibration)"),
                                         ("mix_cov", "#0d3f7a", "M2 + V4-C1 mixture, all runs"),
                                         ("naive_cov", CN, "Naive (6TiSCH runs as Cooja)")]):
        v = [res["m2_agg"][t]["per_metric"][m][key] for t, m in groups]
        ax.bar(xs + (k - 1) * (w + 0.02), [0 if x is None else x for x in v], w, color=col, edgecolor="white", linewidth=1, label=lab)
    ax.axhline(0.95, color=INK2, lw=0.8, ls="--")
    ax.text(-0.45, 0.965, "nominal 0.95", fontsize=7.5, color=INK2, ha="left")
    for b in (3.5, 7.5):
        ax.axvline(b, color="#d0d0d0", lw=0.8)
    ax.set_xticks(xs)
    ax.set_xticklabels(["%s\n%s" % (MNAME[m], TLAB[t] if m == "pdr" else "") for t, m in groups], fontsize=7.5, color=INK)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("share of Cooja runs inside 95% PI", fontsize=8.5, color=INK2)
    ax.legend(fontsize=8, frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(0, 1.13))
    ax.set_title("(d) Zero-shot out-of-topology prediction: 95%% PI coverage (%s rule)" % RULE, fontsize=9.5, color=INK, loc="left", pad=22)
    # (e) median relative error
    ax = fig.add_subplot(gs[1, 2])
    style_axes(ax)
    for k, (key, col, lab) in enumerate([("healthy_rel_err", CC, "M2 (frozen)"), ("naive_rel_err", CN, "Naive")]):
        v = [100 * res["m2_agg"]["all"]["per_metric"][m][key] for m in METRICS]
        xs2 = np.arange(4) + (k - 0.5) * 0.38
        ax.bar(xs2, v, 0.36, color=col, edgecolor="white", linewidth=1, label=lab)
        for x_, v_ in zip(xs2, v):
            ax.text(x_, v_ + 2, "%.0f" % v_, ha="center", fontsize=7.5, color=INK)
    ax.set_xticks(range(4))
    ax.set_xticklabels([MNAME[m] for m in METRICS], fontsize=8, color=INK)
    ax.set_ylabel("|pred. median / Cooja healthy median − 1| [%]", fontsize=8, color=INK2)
    ax.legend(fontsize=8, frameon=False)
    ax.set_title("(e) Healthy-mode median error, all 3 topologies", fontsize=9.5, color=INK, loc="left")
    fig.text(0.01, 0.005, "Cooja/Contiki-NG = high-fidelity reference simulator. New topologies: %d seeds (%d–%d), R1_light and R3_heavy; " % (len(GEN_SEEDS), GEN_SEEDS[0], GEN_SEEDS[-1]) +
             "tree16_v3: 10 seeds. M2 and V4-C1 frozen from benchmark/case_studies/results/translator_model.json (fitted on tree16_v3 only). "
             "docs/GENERALIZATION_RESULTS.md", fontsize=7, color=INK2)
    fig.savefig(FIG, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
