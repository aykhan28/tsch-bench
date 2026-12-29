#!/usr/bin/env python3
"""Seed-count check for the v1.6 results (docs/SEEDS30_CRITICAL_CELLS.md).

Reads a benchmark results tree in which tree16_v3 was run with 30 seeds (3001-3030) in Cooja and 6TiSCH, and
  1. counts the runs that are not healthy under the v2 rule per (simulator, scheduler, profile) cell, for the
     published 10 seeds and for all 30, with Jeffreys 95% intervals;
  2. reruns the M2 leave-one-scheduler-out evaluation (analyze_case_studies.py, --skip-msf) on several seed sets:
     the published 10, all 30, three disjoint 10-seed blocks, and 6TiSCH 10 / Cooja 30;
  3. gives, for the 30-seed run, the M2 per-metric coverage of every held-out scheduler with a Jeffreys 95%
     interval over its 90 Cooja runs (the predictive interval is held fixed, so this is Cooja sampling only).

  python3 benchmark/case_studies/seeds30_summary.py --results-dir <tree with 30 seeds> --out <dir>
"""
import argparse
import collections
import json
import os
import subprocess
import sys

from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
SUBS = ["minimal", "orchestra", "orchestra_sender", "orchestra_link", "dedicated_static"]
PROFILES = ["R1_light", "R2_mod", "R3_heavy"]
METRICS = ["pdr", "lat_s", "dc", "ctrl_rate"]
PUB = list(range(3001, 3011))
ALL = list(range(3001, 3031))
SEED_SETS = [  # (label, 6TiSCH seeds, Cooja seeds)
    ("published 10 / 10 (3001-3010)", "3001-3010", "3001-3010"),
    ("30 / 30 (3001-3030)", "3001-3030", "3001-3030"),
    ("block 2: 10 / 10 (3011-3020)", "3011-3020", "3011-3020"),
    ("block 3: 10 / 10 (3021-3030)", "3021-3030", "3021-3030"),
    ("6TiSCH 10 / Cooja 30", "3001-3010", "3001-3030"),
    ("6TiSCH 30 / Cooja 10", "3001-3030", "3001-3010"),
]


def jeffreys(k, n, a=0.05):
    lo = 0.0 if k == 0 else stats.beta.ppf(a / 2, k + 0.5, n - k + 0.5)
    hi = 1.0 if k == n else stats.beta.ppf(1 - a / 2, k + 0.5, n - k + 0.5)
    return float(lo), float(hi)


def why(kpi):
    """The v2 component(s) that make a run not healthy (docs/METRIC_REVISION_V1_5.md)."""
    if kpi["state"] == "healthy":
        return None
    if kpi["state"] == "not_formed":
        return "not_formed"
    w = []
    if kpi["pdr_offered"] < 0.90:
        w.append("pdr")
    lat = kpi["lat_s"]
    if lat is None or lat != lat:
        w.append("no_delivery")
    elif lat > 10.0:
        w.append("lat")
    return "+".join(w) or kpi["state"]


def cell_counts(results):
    out = {}
    for sub in SUBS:
        for line in open(os.path.join(results, "tree16_v3", sub, "runs.jsonl")):
            r = json.loads(line)
            if r["sim"] not in ("cooja", "6tisch") or r["profile"] not in PROFILES:
                continue
            out.setdefault((r["sim"], sub, r["profile"]), {})[r["seed"]] = r["kpi"]
    return out


def m2_run(results, src, coo, outdir):
    os.makedirs(outdir, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(HERE, "analyze_case_studies.py"), "--skip-msf", "--results-dir", results,
                    "--src-seeds", src, "--cooja-seeds", coo, "--out", outdir], check=True, stdout=subprocess.DEVNULL)
    return json.load(open(os.path.join(outdir, "case_studies.json")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", required=True)
    ap.add_argument("--published", default=os.path.join(BENCH, "results"), help="published results tree (10 seeds)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    C = cell_counts(a.results_dir)
    P = cell_counts(a.published)

    # reproduction check: the first 10 seeds must equal the published records exactly
    mism = [(k, s) for k, d in P.items() for s, kpi in d.items() if C.get(k, {}).get(s) != kpi]
    summary = {"n_cells": len(C), "published_runs_compared": sum(len(d) for d in P.values()),
               "published_runs_mismatching": len(mism), "mismatch": ["%s/%s/%s/%d" % (*k, s) for k, s in mism][:20],
               "cells": {}, "m2": {}}

    L = ["### Table S-1 — Runs not healthy under the v2 rule, 10 vs 30 seeds (Jeffreys 95% interval)", "",
         "| Simulator | Scheduler | Profile | 10 seeds (3001–3010) | 30 seeds (3001–3030) | 30 seeds: why not healthy |",
         "|---|---|---|---|---|---|"]
    for sim in ("cooja", "6tisch"):
        for sub in SUBS:
            for pr in PROFILES:
                d = C[(sim, sub, pr)]
                assert sorted(d) == ALL, (sim, sub, pr, len(d))
                k10 = sum(d[s]["state"] != "healthy" for s in PUB)
                k30 = sum(d[s]["state"] != "healthy" for s in ALL)
                w = collections.Counter(why(d[s]) for s in ALL if why(d[s]))
                summary["cells"]["%s/%s/%s" % (sim, sub, pr)] = {"k10": k10, "k30": k30, "ci10": jeffreys(k10, 10),
                                                                 "ci30": jeffreys(k30, 30), "why30": dict(w)}
                L.append("| %s | %s | %s | %d/10 [%.2f, %.2f] | %d/30 [%.2f, %.2f] | %s |" % (
                    sim, sub, pr, k10, *jeffreys(k10, 10), k30, *jeffreys(k30, 30),
                    ", ".join("%s %d" % kv for kv in sorted(w.items())) or "—"))

    L += ["", "### Table S-2 — M2 (leave-one-scheduler-out) CSPA per held-out scheduler, by seed set", "",
          "6TiSCH seeds / Cooja seeds. Cells with no healthy Cooja run are left out of the calibration (v1.6 rule).", "",
          "| Seed set | " + " | ".join(SUBS) + " | cells left out |", "|---|" + "---|" * (len(SUBS) + 1)]
    for lab, src, coo in SEED_SETS:
        r = m2_run(a.results_dir, src, coo, os.path.join(a.out, "m2_" + src + "_" + coo))
        summary["m2"][lab] = {"cspa": {s: r["agg"][s]["m2"]["cspa"] for s in SUBS},
                              "cov": {s: {m: r["agg"][s]["m2"][m]["cov"] for m in METRICS} for s in SUBS},
                              "left_out": r["cal_cells_without_healthy_cooja"],
                              "b": {m: [r["cal_full"][m]["b"], *r["cal_full"][m]["b_ci95"]] for m in METRICS}}
        L.append("| %s | %s | %s |" % (lab, " | ".join("%.2f" % r["agg"][s]["m2"]["cspa"] for s in SUBS),
                                      ", ".join(r["cal_cells_without_healthy_cooja"]) or "none"))
        if src == coo == "3001-3030":
            full = r

    L += ["", "### Table S-3 — 30 seeds: M2 coverage per metric of each held-out scheduler (Jeffreys 95%, 90 Cooja runs)", "",
          "| Scheduler | PDR | Latency | DC | Control |", "|---|---|---|---|---|"]
    for s in SUBS:
        row = []
        for m in METRICS:
            k = sum(round(full["cells"]["%s/%s" % (s, pr)]["m2"][m]["score"]["cov"] * full["cells"]["%s/%s" % (s, pr)]["cooja"]["n"])
                    for pr in PROFILES)
            n = sum(full["cells"]["%s/%s" % (s, pr)]["cooja"]["n"] for pr in PROFILES)
            row.append("%.2f [%.2f, %.2f]" % (k / n, *jeffreys(k, n)))
        L.append("| %s | %s |" % (s, " | ".join(row)))
    L += ["", "### Table S-4 — M2 calibration slope b on all five schedulers [95% cluster-bootstrap CI]", "",
          "| Seed set | PDR | Latency | DC | Control |", "|---|---|---|---|---|"]
    for lab, v in summary["m2"].items():
        L.append("| %s | %s |" % (lab, " | ".join("%.2f [%.2f, %.2f]" % tuple(v["b"][m]) for m in METRICS)))
    L += ["", "Reproduction: %d published runs compared with the same seeds rerun here, %d differ." % (
        summary["published_runs_compared"], summary["published_runs_mismatching"])]
    json.dump(summary, open(os.path.join(a.out, "seeds30_summary.json"), "w"), indent=1)
    open(os.path.join(a.out, "seeds30_tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
