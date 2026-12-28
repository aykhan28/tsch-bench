#!/usr/bin/env python3
"""Score testbed runs with the benchmark's KPI code and compare them with Cooja.  [PROPOSED]

  python3 benchmark/testbed/iotlab/score_testbed.py benchmark/testbed/iotlab/logs [--twin grenoble16_dgrm grenoble16_udgm]

For every logs/<scenario>/<submission>/<profile>/rep_<n>/ it converts the serial log (to_cooja_log.py) into
benchmark/results/runs/<scenario>/<submission>/iotlab/<profile>/seed_<n>/, computes the KPIs with
harness/kpi.py exactly as for a Cooja run (same parser, same collapse rule), and writes
  benchmark/results/testbed/iotlab_runs.jsonl   one record per run
  benchmark/results/testbed/iotlab_vs_cooja.md  per cell: not-healthy k/n with Jeffreys 95 % interval and
                                                healthy medians, testbed next to the Cooja results
Runs that cannot be converted are listed with the reason and left out. With --twin, each named Cooja twin scenario
(benchmark/testbed/twin: same 16 nodes and positions as the testbed) gets its own k/n and healthy-median columns.
"""
import glob
import json
import os
import sys

import numpy as np
from scipy.stats import beta

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, BENCH)
sys.path.insert(0, HERE)
from harness.kpi import run_kpis      # noqa: E402
from to_cooja_log import convert     # noqa: E402

OUT = os.path.join(BENCH, "results", "testbed")
MET = [("pdr_offered", "%.3f"), ("lat_s", "%.2f"), ("dc", "%.4f")]


def jeff(k, n):
    return (0.0 if k == 0 else beta.ppf(0.025, k + .5, n - k + .5), 1.0 if k == n else beta.ppf(0.975, k + .5, n - k + .5))


def cell(recs):
    n = len(recs)
    k = sum(r["kpi"]["collapse"] for r in recs)
    nf = sum(r["kpi"]["state"] == "not_formed" for r in recs)
    h = [r["kpi"] for r in recs if not r["kpi"]["collapse"]]
    med = {m: (f % float(np.median([x[m] for x in h if x.get(m) is not None]))) if any(x.get(m) is not None for x in h) else "—"
           for m, f in MET}
    lo, hi = jeff(k, n) if n else (float("nan"),) * 2
    return "%d/%d%s [%.2f, %.2f]" % (k, n, " (%d nf)" % nf if nf else "", lo, hi), med


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("logs")
    ap.add_argument("--twin", nargs="*", default=[])
    a = ap.parse_args()
    logs = a.logs
    os.makedirs(OUT, exist_ok=True)
    recs, bad = [], []
    for d in sorted(glob.glob(os.path.join(logs, "*", "*", "*", "rep_*"))):
        sc, sub, pr, rep = d.split(os.sep)[-4:]
        dst = os.path.join(BENCH, "results", "runs", sc, sub, "iotlab", pr, "seed_" + rep.split("_")[1])
        try:
            convert(d, dst)
        except SystemExit as e:
            bad.append((d, str(e)))
            continue
        scenario = json.load(open(os.path.join(BENCH, "scenarios", sc + ".json")))
        k = run_kpis(scenario, "cooja", dst, pr)
        if k is None:
            bad.append((d, "no KPIs (log incomplete)"))
            continue
        recs.append({"sim": "iotlab", "scenario": sc, "submission": sub, "profile": pr, "rep": int(rep.split("_")[1]), "kpi": k})
    with open(os.path.join(OUT, "iotlab_runs.jsonl"), "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    L = ["# Testbed (FIT IoT-LAB M3) vs Cooja", "",
         "Not healthy k/n [Jeffreys 95 %] under the v2 rule; healthy medians of PDR against the offered load, latency [s], duty cycle.", "",
         "| Scenario | Scheduler | Profile | Testbed k/n | Cooja k/n | Testbed healthy PDR · lat · DC | Cooja healthy PDR · lat · DC |"
         + "".join(" %s k/n | %s healthy PDR · lat · DC |" % (tw, tw) for tw in a.twin),
         "|---|---|---|---|---|---|---|" + "---|---|" * len(a.twin)]
    for sc, sub, pr in sorted({(r["scenario"], r["submission"], r["profile"]) for r in recs}):
        t = [r for r in recs if (r["scenario"], r["submission"], r["profile"]) == (sc, sub, pr)]
        cj = os.path.join(BENCH, "results", sc, sub, "runs.jsonl")
        c = [r for r in map(json.loads, open(cj)) if r["sim"] == "cooja" and r["profile"] == pr and r.get("kpi")] if os.path.exists(cj) else []
        (tk, tm), (ck, cm) = cell(t), cell(c)
        row = "| %s | %s | %s | %s | %s | %s | %s |" % (sc, sub, pr, tk, ck, " · ".join(tm[m] for m, _ in MET), " · ".join(cm[m] for m, _ in MET))
        for tw in a.twin:
            tj = os.path.join(BENCH, "results", tw, sub, "runs.jsonl")
            w = [r for r in map(json.loads, open(tj)) if r["profile"] == pr and r.get("kpi")] if os.path.exists(tj) else []
            wk, wm = cell(w)
            row += " %s | %s |" % (wk, " · ".join(wm[m] for m, _ in MET))
        L.append(row)
    if bad:
        L += ["", "Runs left out:", ""] + ["- `%s`: %s" % (os.path.relpath(d, logs), why) for d, why in bad]
    open(os.path.join(OUT, "iotlab_vs_cooja.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
