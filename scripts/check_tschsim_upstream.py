#!/usr/bin/env python3
"""Rerun every published TSCH-Sim run with the TSCH-Sim checked out in repos/tsch-sim and compare its KPIs with the
committed record (docs/TSCHSIM_UPSTREAM_FIX.md).

  python3 scripts/check_tschsim_upstream.py --out <dir> [--jobs 3] [--extra-seeds 30]

Raw outputs go to <dir>/runs/...; a table of (scenario, scheduler, profile, seed, identical?) to <dir>/compare.json.
With --extra-seeds N, tree16_v3 Orchestra RB and Minimal are also run for seeds beyond the published ones up to N
and compared with the heap-patched 30-seed rescore CSV given by --csv (fields lat_s, dc, pdr_offered, state).
"""
import argparse
import csv
import glob
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
BENCH = os.path.join(REPO, "benchmark")
sys.path.insert(0, BENCH)
sys.path.insert(0, os.path.join(BENCH, "harness"))
from adapters import RunSpec                      # noqa: E402
from adapters import sixtisch, tschsim, cooja     # noqa: E402,F401
from run_benchmark import load, one               # noqa: E402

KEYS = ("pdr", "pdr_net", "pdr_offered", "lat_s", "dc", "state", "formed", "participation")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--csv")
    ap.add_argument("--extra-seeds", type=int, default=0)
    a = ap.parse_args()
    jobs, ref = [], {}
    for p in sorted(glob.glob(os.path.join(BENCH, "results", "*", "*", "runs.jsonl"))):
        sc_id, sid = p.split(os.sep)[-3:-1]
        if sc_id in ("runs", "generalization"):
            continue
        sc, sub = load("scenario", sc_id), load("submission", sid)
        for r in map(json.loads, open(p)):
            if r["sim"] != "tschsim" or not r.get("kpi"):
                continue
            out = os.path.join(a.out, "runs", sc_id, sid, r["profile"], "seed_%d" % r["seed"])
            jobs.append((RunSpec(sc, r["profile"], r["seed"], sub, out), "tschsim"))
            ref[(sc_id, sid, r["profile"], r["seed"])] = r["kpi"]
    if a.csv and a.extra_seeds:
        sc = load("scenario", "tree16_v3")
        for row in csv.DictReader(open(a.csv)):
            k = (row["scen"], row["sub"], row["prof"], int(row["seed"]))
            if row["sim"] != "tschsim" or k in ref or row["scen"] != "tree16_v3":
                continue
            sub = load("submission", row["sub"])
            out = os.path.join(a.out, "runs", k[0], k[1], k[2], "seed_%d" % k[3])
            jobs.append((RunSpec(sc, k[2], k[3], sub, out), "tschsim"))
            ref[k] = {"lat_s": float(row["lat_s"]), "dc": float(row["dc"]), "pdr_offered": float(row["pdr_offered"]),
                      "state": row["state"], "_from": "csv"}
    print("%d TSCH-Sim runs" % len(jobs), flush=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        recs = list(ex.map(one, jobs))
    rows, n_same = [], 0
    for (spec, _), r in zip(jobs, recs):
        k = (spec.scenario["id"], spec.submission["id"], spec.profile, spec.seed)
        old, new = ref[k], r.get("kpi") or {}
        keys = [x for x in KEYS if x in old]
        diff = {x: [old[x], new.get(x)] for x in keys
                if (old[x] != new.get(x)) and not (isinstance(old[x], float) and isinstance(new.get(x), float)
                                                    and old.get("_from") == "csv" and abs(old[x] - new[x]) <= 1e-9 * max(1, abs(old[x])))}
        same = not diff
        n_same += same
        rows.append({"key": k, "source": old.get("_from", "record"), "identical": same, "diff": diff})
    json.dump({"n": len(rows), "identical": n_same, "rows": rows}, open(os.path.join(a.out, "compare.json"), "w"), indent=1)
    print("identical %d of %d" % (n_same, len(rows)))
    for r in rows:
        if not r["identical"]:
            print("DIFF", r["key"], r["diff"])


if __name__ == "__main__":
    main()
