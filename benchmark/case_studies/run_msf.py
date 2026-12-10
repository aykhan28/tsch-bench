#!/usr/bin/env python3
"""Case study A: run the 6TiSCH Simulator's native MSF (RFC 9033) on tree16_v3 with the benchmark harness.  [PROPOSED]

  python3 benchmark/case_studies/run_msf.py [--submission msf|msf_l101] [--profiles ...] [--seeds 10] [-P 6]

MSF exists only in the 6TiSCH Simulator, so only that adapter runs. The submission lives outside
benchmark/submissions/ so the Cooja-ranked leaderboard does not pick it up.
Raw outputs:  benchmark/results/runs/tree16_v3/msf/6tisch/<profile>/seed_<s>/   (git-ignored)
Run records:  benchmark/case_studies/results/msf/runs.jsonl
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import jsonschema

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
sys.path.insert(0, os.path.join(BENCH, "harness"))
from adapters import RunSpec                      # noqa: E402
from adapters import sixtisch, tschsim, cooja     # noqa: E402,F401  (registration)
from run_benchmark import load, one               # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profiles", nargs="+", default=["R1_light", "R2_mod", "R3_heavy"])
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("-P", type=int, default=6)
    ap.add_argument("--submission", default="msf", help="folder under benchmark/case_studies/")
    a = ap.parse_args()
    sc = load("scenario", "tree16_v3")
    sub = json.load(open(os.path.join(HERE, a.submission, "submission.json")))
    jsonschema.validate(sub, json.load(open(os.path.join(BENCH, "schemas", "submission.schema.json"))))
    jobs = []
    for pr in a.profiles:
        for s in sc["seeds"]["list"][:a.seeds]:
            out = os.path.join(BENCH, "results", "runs", sc["id"], sub["id"], "6tisch", pr, "seed_%d" % s)
            jobs.append((RunSpec(sc, pr, s, sub, out), "6tisch"))
    print("%d MSF jobs" % len(jobs), flush=True)
    with ThreadPoolExecutor(a.P) as ex:
        recs = list(ex.map(one, jobs))
    res = os.path.join(HERE, "results", sub["id"])
    os.makedirs(res, exist_ok=True)
    with open(os.path.join(res, "runs.jsonl"), "w") as f:
        for r in sorted(recs, key=lambda r: (r["profile"], r["seed"])):
            f.write(json.dumps(r) + "\n")
    print("failed: %d" % sum(1 for r in recs if not r.get("kpi")))


if __name__ == "__main__":
    main()
