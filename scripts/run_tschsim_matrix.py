#!/usr/bin/env python3
"""Run TSCH-Sim (the checkout in repos/tsch-sim) on every published cell with a given seed range and write records
(docs/TSCHSIM_PR39.md).

  python3 scripts/run_tschsim_matrix.py --out <dir> [--jobs 2] [--tree16-seeds 3001-3030] [--gen-seeds 4001-4030]

Records: <dir>/<scenario>/<scheduler>/runs.jsonl (TSCH-Sim only). Raw outputs: <dir>/runs/...
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(os.path.dirname(HERE), "benchmark")
sys.path.insert(0, BENCH)
sys.path.insert(0, os.path.join(BENCH, "harness"))
from adapters import RunSpec                      # noqa: E402
from adapters import sixtisch, tschsim, cooja     # noqa: E402,F401
from run_benchmark import load, one               # noqa: E402

CELLS = {"tree16_v3": (["minimal", "orchestra", "orchestra_sender", "orchestra_link", "dedicated_static"],
                       ["R1_light", "R2_mod", "R3_heavy"]),
         "t_small_10n": (["minimal", "orchestra", "dedicated_static"], ["R1_light", "R3_heavy"]),
         "t_dense_24n": (["minimal", "orchestra", "dedicated_static"], ["R1_light", "R3_heavy"]),
         "t_deep_20n": (["minimal", "orchestra", "dedicated_static"], ["R1_light", "R3_heavy"])}


def rng(s):
    a, b = map(int, s.split("-"))
    return list(range(a, b + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--tree16-seeds", default="3001-3030")
    ap.add_argument("--gen-seeds", default="4001-4030")
    a = ap.parse_args()
    jobs = []
    for sc_id, (subs, profiles) in CELLS.items():
        sc = load("scenario", sc_id)
        seeds = rng(a.tree16_seeds if sc_id == "tree16_v3" else a.gen_seeds)
        for sid in subs:
            sub = load("submission", sid)
            for pr in profiles:
                for s in seeds:
                    out = os.path.join(a.out, "runs", sc_id, sid, pr, "seed_%d" % s)
                    jobs.append((RunSpec(sc, pr, s, sub, out), "tschsim"))
    print("%d TSCH-Sim runs" % len(jobs), flush=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        recs = list(ex.map(one, jobs))
    by = {}
    for (spec, _), r in zip(jobs, recs):
        by.setdefault((spec.scenario["id"], spec.submission["id"]), []).append(r)
    for (sc_id, sid), rs in by.items():
        d = os.path.join(a.out, sc_id, sid)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "runs.jsonl"), "w") as f:
            for r in sorted(rs, key=lambda r: (r["profile"], r["seed"])):
                f.write(json.dumps(r) + "\n")
    print("failed: %d" % sum(1 for r in recs if not r.get("kpi")))


if __name__ == "__main__":
    main()
