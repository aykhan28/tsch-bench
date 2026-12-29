#!/usr/bin/env python3
"""TSCH-Sim with and without upstream PR #39, against Cooja (docs/TSCHSIM_PR39.md).

  python3 scripts/tschsim_pr39_analysis.py --old <dir> --new <dir> [--abl name=<dir> ...]

<dir> as written by scripts/run_tschsim_matrix.py. Cooja reference: the 30-seed Cooja records of branch
seeds-30-critical (tree16_v3) and gen-30-seeds (generalization topologies), read with git show.
Writes benchmark/case_studies/tschsim_pr39/{pr39.json,pr39.md}.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "benchmark"))
from metrics.tri_modal_scorer import cscs   # noqa: E402

CELLS = {"tree16_v3": (["minimal", "orchestra", "orchestra_sender", "orchestra_link", "dedicated_static"],
                       ["R1_light", "R2_mod", "R3_heavy"]),
         "t_small_10n": (["minimal", "orchestra", "dedicated_static"], ["R1_light", "R3_heavy"]),
         "t_dense_24n": (["minimal", "orchestra", "dedicated_static"], ["R1_light", "R3_heavy"]),
         "t_deep_20n": (["minimal", "orchestra", "dedicated_static"], ["R1_light", "R3_heavy"])}
REF = {"tree16_v3": "origin/seeds-30-critical", "t_small_10n": "origin/gen-30-seeds",
       "t_dense_24n": "origin/gen-30-seeds", "t_deep_20n": "origin/gen-30-seeds"}
RANKED = ["minimal", "orchestra", "orchestra_sender", "orchestra_link"]   # the static reference is unranked


def cooja(sc, sub):
    txt = subprocess.run(["git", "-C", REPO, "show", "%s:benchmark/results_seeds30/%s/%s/runs.jsonl" % (REF[sc], sc, sub)],
                         capture_output=True, text=True, check=True).stdout
    return [json.loads(l) for l in txt.splitlines() if l.strip()]


def ts(d, sc, sub):
    p = os.path.join(d, sc, sub, "runs.jsonl")
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def kp(recs, pr, sim=None, seeds=None):
    return [r["kpi"] for r in recs if r["profile"] == pr and r.get("kpi") and (sim is None or r["sim"] == sim)
            and (seeds is None or r["seed"] in seeds)]


def summ(k):
    h = [x for x in k if not x["collapse"]]
    med = lambda m: float(np.median([x[m] for x in h if x.get(m) is not None])) if h else None
    return {"n": len(k), "not_healthy": int(sum(x["collapse"] for x in k)), "p": float(np.mean([x["collapse"] for x in k])) if k else None,
            "lat": med("lat_s"), "pdr": med("pdr_offered"), "dc": med("dc")}


def key(s):
    return (s["p"], -round(s["pdr"], 2) if s["pdr"] is not None else 0, s["lat"] if s["lat"] is not None else 1e9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--abl", nargs="*", default=[])
    a = ap.parse_args()
    out = {"cells": {}, "order": {}, "ablation": {}}
    for sc, (subs, profiles) in CELLS.items():
        for sub in subs:
            c, o, n = cooja(sc, sub), ts(a.old, sc, sub), ts(a.new, sc, sub)
            for pr in profiles:
                kc, ko, kn = kp(c, pr, "cooja"), kp(o, pr), kp(n, pr)
                if not (kc and ko and kn):
                    continue
                out["cells"]["%s/%s/%s" % (sc, sub, pr)] = {
                    "cooja": summ(kc), "old": summ(ko), "new": summ(kn),
                    "cscs_old": cscs(ko, kc)["cscs"], "cscs_new": cscs(kn, kc)["cscs"],
                    "n_state_changed": None}
        for pr in profiles:
            row = {}
            for who in ("cooja", "old", "new"):
                ss = {s: out["cells"].get("%s/%s/%s" % (sc, s, pr), {}).get(who) for s in subs if s in RANKED}
                if all(ss.values()) and len(ss) >= 2:
                    row[who] = sorted(ss, key=lambda s: key(ss[s]))
            if len(row) == 3:
                rc = {s: i for i, s in enumerate(row["cooja"])}
                row["spearman_old"] = float(stats.spearmanr([rc[s] for s in row["old"]], range(len(row["old"]))).correlation)
                row["spearman_new"] = float(stats.spearmanr([rc[s] for s in row["new"]], range(len(row["new"]))).correlation)
                out["order"]["%s/%s" % (sc, pr)] = row
    # ablation on the published seeds: which commit of PR #39 changes which runs
    for spec in a.abl:
        name, d = spec.split("=", 1)
        changed, states = 0, 0
        total = 0
        for sc, (subs, profiles) in CELLS.items():
            for sub in subs:
                o = {(r["profile"], r["seed"]): r["kpi"] for r in ts(a.old, sc, sub) if r.get("kpi")}
                for r in ts(d, sc, sub):
                    k = (r["profile"], r["seed"])
                    if k not in o or not r.get("kpi"):
                        continue
                    total += 1
                    x, y = o[k], r["kpi"]
                    if any(x.get(m) != y.get(m) for m in ("pdr_offered", "lat_s", "dc", "state")):
                        changed += 1
                    states += x["state"] != y["state"]
        out["ablation"][name] = {"runs": total, "changed": changed, "state_changed": states}
    # aggregates
    C = out["cells"]
    agg = {}
    for who in ("old", "new"):
        agg[who] = {"mean_cscs": float(np.mean([v["cscs_%s" % who] for v in C.values()])),
                    "mean_abs_p_gap": float(np.mean([abs(v[who]["p"] - v["cooja"]["p"]) for v in C.values()])),
                    "lat_ratio_median": float(np.median([v[who]["lat"] / v["cooja"]["lat"] for v in C.values()
                                                         if v[who]["lat"] and v["cooja"]["lat"]])),
                    "mean_spearman": float(np.mean([v["spearman_%s" % who] for v in out["order"].values()]))}
    out["aggregate"] = agg
    D = os.path.join(REPO, "benchmark", "case_studies", "tschsim_pr39")
    os.makedirs(D, exist_ok=True)
    json.dump(out, open(os.path.join(D, "pr39.json"), "w"), indent=1)
    L = ["# TSCH-Sim 52a55b2 (old) vs. with PR #39 (new), against Cooja (30 seeds)", "",
         "| | mean CSCS vs Cooja | mean abs(P_ts − P_cooja) | median latency ratio TSCH-Sim/Cooja | mean order Spearman vs Cooja |",
         "|---|---|---|---|---|"]
    for who in ("old", "new"):
        g = agg[who]
        L.append("| %s | %.3f | %.3f | %.2f | %.2f |" % (who, g["mean_cscs"], g["mean_abs_p_gap"], g["lat_ratio_median"], g["mean_spearman"]))
    L += ["", "## Cells that change (not-healthy count, healthy median latency, CSCS)", "",
          "| Cell | Cooja not healthy | TSCH-Sim old → new not healthy | latency old → new (Cooja) | CSCS old → new |", "|---|---|---|---|---|"]
    f = lambda x: "%.3f" % x if x is not None else "–"
    for k, v in C.items():
        if v["old"] != v["new"]:
            L.append("| %s | %d/%d | %d → %d /%d | %s → %s (%s) s | %.2f → %.2f |" % (
                k, v["cooja"]["not_healthy"], v["cooja"]["n"], v["old"]["not_healthy"], v["new"]["not_healthy"], v["new"]["n"],
                f(v["old"]["lat"]), f(v["new"]["lat"]), f(v["cooja"]["lat"]), v["cscs_old"], v["cscs_new"]))
    L += ["", "## Order of the ranked schedulers (leaderboard key, PDR at 1%)", "",
          "| Scenario/profile | Cooja | TSCH-Sim old | TSCH-Sim new | Spearman old → new |", "|---|---|---|---|---|"]
    for k, v in out["order"].items():
        L.append("| %s | %s | %s | %s | %.2f → %.2f |" % (k, " > ".join(v["cooja"]), " > ".join(v["old"]), " > ".join(v["new"]),
                                                         v["spearman_old"], v["spearman_new"]))
    if out["ablation"]:
        L += ["", "## Ablation on the published seeds: each PR #39 commit alone on top of 52a55b2", "",
              "| Commit | runs | KPIs changed | state changed |", "|---|---|---|---|"]
        for k, v in out["ablation"].items():
            L.append("| %s | %d | %d | %d |" % (k, v["runs"], v["changed"], v["state_changed"]))
    open(os.path.join(D, "pr39.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
