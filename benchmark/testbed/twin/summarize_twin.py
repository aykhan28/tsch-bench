#!/usr/bin/env python3
"""Per-cell table of the Cooja twin runs, next to the tree16_v3 Cooja reference.  [PROPOSED]

  python3 benchmark/testbed/twin/summarize_twin.py grenoble16_dgrm grenoble16_udgm > benchmark/results/testbed_twin/twin_cells.md

Not healthy k/n (v2 rule) with Jeffreys 95 % interval and the not-formed count; medians of PDR against the offered
load, latency and duty cycle over all runs of the cell (the testbed pilots were not healthy, so all-run medians are
what a 5-repetition testbed cell can be compared with), and over the healthy runs.
"""
import json
import os
import statistics as st
import sys

from scipy.stats import beta

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SUBS = ["minimal", "orchestra", "orchestra_fix3355", "orchestra_sender", "orchestra_link"]
PROFILES = ["R1_light", "R3_heavy"]


def jeff(k, n):
    return (0.0 if k == 0 else beta.ppf(0.025, k + .5, n - k + .5), 1.0 if k == n else beta.ppf(0.975, k + .5, n - k + .5))


def med(v, f):
    v = [x for x in v if x is not None]
    return f % st.median(v) if v else "—"


def cell(rs):
    k = [r["kpi"] for r in rs if r.get("kpi")]
    n = len(k)
    bad = sum(x["state"] != "healthy" for x in k)
    nf = sum(x["state"] == "not_formed" for x in k)
    lo, hi = jeff(bad, n) if n else (float("nan"),) * 2
    h = [x for x in k if x["state"] == "healthy"]
    allm = " · ".join([med([x["pdr_offered"] for x in k], "%.3f"), med([x["lat_s"] for x in k], "%.2f"), med([x["dc"] for x in k], "%.4f")])
    hm = " · ".join([med([x["pdr_offered"] for x in h], "%.3f"), med([x["lat_s"] for x in h], "%.2f"), med([x["dc"] for x in h], "%.4f")])
    return "%d/%d%s [%.2f, %.2f]" % (bad, n, " (%d nf)" % nf if nf else "", lo, hi), allm, hm


def load(sc, sub, pr, sim="cooja"):
    p = os.path.join(WS, "benchmark", "results", sc, sub, "runs.jsonl")
    return [r for r in map(json.loads, open(p)) if r["sim"] == sim and r["profile"] == pr] if os.path.exists(p) else []


def main():
    twins = sys.argv[1:] or ["grenoble16_dgrm", "grenoble16_udgm"]
    L = ["# Cooja twin of the Grenoble testbed: night-campaign cells", "",
         "Not healthy k/n under the v2 rule [Jeffreys 95 %] (nf = not formed); medians of PDR against the offered load · "
         "latency [s] · duty cycle, over all runs and over the healthy runs. tree16_v3 = the benchmark's Cooja reference "
         "topology (10 seeds), for comparison.", ""]
    for pr in PROFILES:
        L += ["## %s" % pr, "", "| Scheduler | Scenario | k/n not healthy | all runs: PDR · lat · DC | healthy: PDR · lat · DC |",
              "|---|---|---|---|---|"]
        for sub in SUBS:
            for sc in twins + ["tree16_v3"]:
                rs = load(sc, sub, pr)
                if rs:
                    c = cell(rs)
                    L.append("| %s | %s | %s | %s | %s |" % (sub, sc, c[0], c[1], c[2]))
        L.append("")
    print("\n".join(L))


if __name__ == "__main__":
    main()
