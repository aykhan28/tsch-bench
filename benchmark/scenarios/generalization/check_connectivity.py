#!/usr/bin/env python3
"""Runtime connectivity check for the generalization topologies: in a given run, did every non-root node
deliver at least one packet to the root inside the measurement window, and when did each node first join?

  python3 benchmark/scenarios/generalization/check_connectivity.py [--profile R1_light] [--seed 4001]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, BENCH)
from adapters.base import scenario_path   # noqa: E402
from harness.kpi import _module            # noqa: E402

SCEN = ["t_small_10n", "t_dense_24n", "t_deep_20n"]
SUBS = ["dedicated_static", "orchestra", "minimal"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", default="R1_light")
    ap.add_argument("--seed", type=int, default=4001)
    a = ap.parse_args()
    out = []
    for sid in SCEN:
        sc = json.load(open(scenario_path(sid)))
        a3, l_data = _module(sc)
        for sub in SUBS:
            for sim in ("6tisch", "tschsim", "cooja"):
                d = os.path.join(BENCH, "results", "runs", sid, sub, sim, a.profile, "seed_%d" % a.seed)
                p = a3.parse(sim, d)
                r = a3.run_record(sim, p, l_data)
                nodes = r["nodes"]
                silent = sorted(n for n, v in nodes.items() if v["n_rx"] == 0)
                first = {n: min([t for t, k, e in p["jev"].get(n, []) if k == "parent" and e] or [float("inf")]) for n in a3.NODES}
                rec = {"scenario": sid, "submission": sub, "sim": sim, "nodes": len(nodes),
                       "delivering_nodes": len(nodes) - len(silent), "silent": silent,
                       "last_first_parent_s": max(first.values())}
                out.append(rec)
                print("%-12s %-16s %-7s delivering %2d/%2d  last node got a parent at %6.0f s %s" % (
                    sid, sub, sim, rec["delivering_nodes"], rec["nodes"], rec["last_first_parent_s"],
                    "silent=%s" % silent if silent else ""))
    res = os.path.join(BENCH, "results", "generalization")
    os.makedirs(res, exist_ok=True)
    json.dump(out, open(os.path.join(res, "connectivity_%s_%d.json" % (a.profile, a.seed)), "w"), indent=1)
    print("all nodes delivering in all runs:", all(r["delivering_nodes"] == r["nodes"] for r in out))


if __name__ == "__main__":
    main()
