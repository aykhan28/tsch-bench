#!/usr/bin/env python3
"""Run a scheduler variant kept outside benchmark/submissions/ in one simulator on one scenario.

  python3 benchmark/case_studies/run_variant.py --dir numbering_6tisch --submission rbc_6t_perm0 --sim 6tisch \
      [--scenario tree16_v3] [--profiles R1_light] [--seeds 3] [--jobs 2]

Raw outputs: benchmark/results/runs/<scenario>/<id>/<sim>/...  Records (merged with earlier calls):
benchmark/case_studies/results/<dir>/<scenario>/<id>/runs.jsonl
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
from adapters import sixtisch, tschsim, cooja     # noqa: E402,F401
from run_benchmark import load, one               # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--sim", required=True, choices=["cooja", "6tisch", "tschsim"])
    ap.add_argument("--scenario", default="tree16_v3")
    ap.add_argument("--profiles", nargs="+", default=["R1_light"])
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    sc = load("scenario", a.scenario)
    sub = json.load(open(os.path.join(HERE, a.dir, a.submission, "submission.json")))
    jsonschema.validate(sub, json.load(open(os.path.join(BENCH, "schemas", "submission.schema.json"))))
    jobs = [(RunSpec(sc, pr, s, sub, os.path.join(BENCH, "results", "runs", sc["id"], sub["id"], a.sim, pr, "seed_%d" % s)), a.sim)
            for pr in a.profiles for s in sc["seeds"]["list"][:a.seeds]]
    with ThreadPoolExecutor(a.jobs) as ex:
        recs = list(ex.map(one, jobs))
    res = os.path.join(HERE, "results", a.dir, sc["id"], sub["id"])
    os.makedirs(res, exist_ok=True)
    path = os.path.join(res, "runs.jsonl")
    done = {(r["sim"], r["profile"], r["seed"]) for r in recs}
    keep = [r for r in map(json.loads, open(path)) if (r["sim"], r["profile"], r["seed"]) not in done] if os.path.exists(path) else []
    with open(path, "w") as f:
        for r in sorted(keep + recs, key=lambda r: (r["sim"], r["profile"], r["seed"])):
            f.write(json.dumps(r) + "\n")
    print("failed: %d" % sum(1 for r in recs if not r.get("kpi")))


if __name__ == "__main__":
    main()
