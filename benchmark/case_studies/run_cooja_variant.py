#!/usr/bin/env python3
"""Run a Cooja-only scheduler variant kept outside benchmark/submissions/ (so the leaderboard does not pick it up).

  python3 benchmark/case_studies/run_cooja_variant.py --submission rb_hash_reversed [--profiles ...] [--seeds 10] [--max-cooja 2]

Raw outputs: benchmark/results/runs/tree16_v3/<id>/cooja/...   Records: benchmark/case_studies/results/<id>/runs.jsonl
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
    ap.add_argument("--submission", required=True)
    ap.add_argument("--profiles", nargs="+", default=["R1_light", "R2_mod", "R3_heavy"])
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--max-cooja", type=int, default=2)
    a = ap.parse_args()
    sc = load("scenario", "tree16_v3")
    sub = json.load(open(os.path.join(HERE, a.submission, "submission.json")))
    jsonschema.validate(sub, json.load(open(os.path.join(BENCH, "schemas", "submission.schema.json"))))
    jobs = [(RunSpec(sc, pr, s, sub, os.path.join(BENCH, "results", "runs", sc["id"], sub["id"], "cooja", pr, "seed_%d" % s)), "cooja")
            for pr in a.profiles for s in sc["seeds"]["list"][:a.seeds]]
    with ThreadPoolExecutor(a.max_cooja) as ex:
        recs = list(ex.map(one, jobs))
    res = os.path.join(HERE, "results", sub["id"])
    os.makedirs(res, exist_ok=True)
    path = os.path.join(res, "runs.jsonl")
    done = {(r["profile"], r["seed"]) for r in recs}
    keep = [r for r in map(json.loads, open(path)) if (r["profile"], r["seed"]) not in done] if os.path.exists(path) else []
    with open(path, "w") as f:   # records of other profiles/seeds from earlier calls are kept
        for r in sorted(keep + recs, key=lambda r: (r["profile"], r["seed"])):
            f.write(json.dumps(r) + "\n")
    print("failed: %d" % sum(1 for r in recs if not r.get("kpi")))


if __name__ == "__main__":
    main()
