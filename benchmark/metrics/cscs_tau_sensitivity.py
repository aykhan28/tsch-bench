#!/usr/bin/env python3
"""Does CSCS depend on its scale parameter tau? (docs/RANK_STABILITY.md section 4)

CSCS uses exp(-W1 / tau) with tau = 1 on the transformed scale (tri_modal_scorer.py). tau has no external
justification. This recomputes CSCS of every (scenario, scheduler, profile, source simulator) cell for
tau in {0.25, 0.5, 1, 2, 4} and reports the Spearman correlation with tau = 1 and how often the order of the
schedulers by CSCS changes within a (scenario, profile, simulator) group.

  python3 benchmark/metrics/cscs_tau_sensitivity.py [--results benchmark/results] [--out <json>]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from scipy import stats

BENCH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BENCH)
import metrics.tri_modal_scorer as S  # noqa: E402

TAUS = [0.25, 0.5, 1.0, 2.0, 4.0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(BENCH, "results"))
    ap.add_argument("--out", default=os.path.join(BENCH, "leaderboard", "rank_stability", "cscs_tau.json"))
    a = ap.parse_args()
    cells = {}
    for p in glob.glob(os.path.join(a.results, "*", "*", "runs.jsonl")):
        for r in map(json.loads, open(p)):
            if r.get("kpi"):
                cells.setdefault((r["scenario"], r["submission"], r["profile"]), {}).setdefault(r["sim"], []).append(r["kpi"])
    val = {}
    for tau in TAUS:
        for m in S.TAU:
            S.TAU[m] = tau
        val[tau] = {k + (sim,): S.cscs(c[sim], c["cooja"])["cscs"]
                    for k, c in cells.items() for sim in ("6tisch", "tschsim") if sim in c and "cooja" in c}
    keys = sorted(val[1.0])
    base = np.array([val[1.0][k] for k in keys])
    groups = sorted({(k[0], k[2], k[3]) for k in keys})
    out = {"n_cells": len(keys), "n_groups": len(groups), "tau": {}}
    for tau in TAUS:
        x = np.array([val[tau][k] for k in keys])
        flips = 0
        for g in groups:
            ks = [k for k in keys if (k[0], k[2], k[3]) == g]
            flips += sorted(ks, key=lambda k: -val[1.0][k]) != sorted(ks, key=lambda k: -val[tau][k])
        out["tau"][str(tau)] = {"spearman_vs_tau1": float(stats.spearmanr(base, x)[0]), "mean_cscs": float(x.mean()),
                                "groups_with_changed_order": int(flips)}
        print("tau %-5g Spearman vs tau=1 %.3f  mean CSCS %.2f  order changed in %d/%d groups" % (
            tau, out["tau"][str(tau)]["spearman_vs_tau1"], x.mean(), flips, len(groups)))
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
