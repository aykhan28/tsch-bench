#!/usr/bin/env python3
"""Benchmark harness: scenario x submissions x profiles x seeds x simulators -> runs.jsonl -> scores.  [PROPOSED]

  python3 benchmark/harness/run_benchmark.py --scenario tree16_v3 --submissions minimal orchestra \
      --profiles R1_light R3_heavy --seeds 3 [--sims 6tisch tschsim cooja] [-P 6] [--score-only]

Raw outputs:  benchmark/results/runs/<scenario>/<submission>/<sim>/<profile>/seed_<s>/
Run records:  benchmark/results/<scenario>/<submission>/runs.jsonl   (one line per run, KPIs + collapse flag)
Scores:       benchmark/results/<scenario>/<submission>/scores.json  (tri-modal scorer)
Then:         python3 benchmark/leaderboard/build_leaderboard.py
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import jsonschema

BENCH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BENCH)
from adapters import ADAPTERS, RunSpec          # noqa: E402
from adapters import sixtisch, tschsim, cooja   # noqa: E402,F401  (registration)
from harness.kpi import run_kpis                 # noqa: E402
from metrics.tri_modal_scorer import score_submission  # noqa: E402

SIMS = ["6tisch", "tschsim", "cooja"]


def load(kind, ident):
    schema = json.load(open(os.path.join(BENCH, "schemas", "%s.schema.json" % kind)))
    path = (os.path.join(BENCH, "scenarios", ident + ".json") if kind == "scenario"
            else os.path.join(BENCH, "submissions", ident, "submission.json"))
    doc = json.load(open(path))
    jsonschema.validate(doc, schema)
    return doc


def one(job):
    spec, sim = job
    meta_p = os.path.join(spec.outdir, "run_meta.json")
    if os.path.exists(meta_p) and json.load(open(meta_p)).get("exit_code") == 0:
        meta = json.load(open(meta_p))
    else:
        meta = ADAPTERS[sim].run(spec)
    rec = dict(meta)
    try:
        rec["kpi"] = run_kpis(spec.scenario, sim, spec.outdir) if meta["exit_code"] == 0 else None
    except Exception as e:  # a parser failure is recorded, never silently dropped
        rec["kpi"], rec["error"] = None, "%s: %s" % (type(e).__name__, e)
    print("%-9s %-8s %-10s %d rc=%s %6.1fs %s" % (spec.submission["id"], sim, spec.profile, spec.seed,
          meta["exit_code"], meta["wallclock_s"], "OK" if rec["kpi"] else "NO-KPI " + rec.get("error", "")), flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--submissions", nargs="+", required=True)
    ap.add_argument("--profiles", nargs="+")
    ap.add_argument("--seeds", type=int, default=3, help="first N seeds of the scenario seed list")
    ap.add_argument("--sims", nargs="+", default=SIMS)
    ap.add_argument("-P", type=int, default=6)
    ap.add_argument("--score-only", action="store_true")
    a = ap.parse_args()
    sc = load("scenario", a.scenario)
    profiles = a.profiles or list(sc["traffic"]["profiles"])
    seeds = sc["seeds"]["list"][:a.seeds]
    for sid in a.submissions:
        sub = load("submission", sid)
        res_dir = os.path.join(BENCH, "results", sc["id"], sid)
        os.makedirs(res_dir, exist_ok=True)
        if not a.score_only:
            jobs = []
            for sim in a.sims:
                for pr in profiles:
                    for s in seeds:
                        out = os.path.join(BENCH, "results", "runs", sc["id"], sid, sim, pr, "seed_%d" % s)
                        spec = RunSpec(sc, pr, s, sub, out)
                        if ADAPTERS[sim].available(spec):
                            jobs.append((spec, sim))
            # Cooja first (longest), then the source simulators
            jobs.sort(key=lambda j: SIMS.index(j[1]) * -1)
            with ThreadPoolExecutor(a.P) as ex:
                recs = list(ex.map(one, jobs))
            with open(os.path.join(res_dir, "runs.jsonl"), "w") as f:
                for r in sorted(recs, key=lambda r: (r["sim"], r["profile"], r["seed"])):
                    f.write(json.dumps(r) + "\n")
        recs = [json.loads(l) for l in open(os.path.join(res_dir, "runs.jsonl"))]
        scores = score_submission(sc, sub, recs)
        json.dump(scores, open(os.path.join(res_dir, "scores.json"), "w"), indent=1)
        print("scored %s: %d runs -> %s" % (sid, len(recs), os.path.relpath(os.path.join(res_dir, "scores.json"), BENCH)))


if __name__ == "__main__":
    main()
