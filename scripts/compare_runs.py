#!/usr/bin/env python3
"""Compare regenerated benchmark results with the published ones (used by scripts/reproduce.sh).

  python3 scripts/compare_runs.py --published <dir> --regenerated <dir> [--out report.md]

Both directories are copies of benchmark/results (and optionally benchmark/case_studies/results). For every run record
(one line of a runs.jsonl) in --regenerated, the record with the same (scenario, submission, simulator, profile, seed)
is looked up in --published and the KPI dicts are compared value by value: exactly by default, or within --rtol.
Wall-clock time and other bookkeeping fields are ignored. Derived files (scores.json) are compared numerically.
Exit code 0 when everything regenerated matches, 1 otherwise.
"""
import argparse
import glob
import json
import math
import os
import sys

IGNORE = {"wallclock_s"}


def records(root):
    out = {}
    for p in glob.glob(os.path.join(root, "**", "runs.jsonl"), recursive=True):
        for line in open(p):
            if line.strip():
                r = json.loads(line)
                out[(r.get("scenario", "tree16_v3"), r["submission"], r["sim"], r["profile"], r["seed"])] = r
    return out


def same(a, b, rtol):
    if isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) and math.isnan(b):
            return True
        return a == b if rtol == 0 else math.isclose(a, b, rel_tol=rtol, abs_tol=rtol)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], rtol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, rtol) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return same(float(a), float(b), rtol)
    return a == b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--published", required=True)
    ap.add_argument("--regenerated", required=True)
    ap.add_argument("--rtol", type=float, default=0.0)
    ap.add_argument("--out")
    ap.add_argument("--no-scores", action="store_true", help="skip scores.json (subset runs)")
    a = ap.parse_args()
    pub, new = records(a.published), records(a.regenerated)
    ident, diff, missing, failed, oldfmt = [], [], [], [], []
    for k, r in sorted(new.items()):
        if not r.get("kpi"):
            failed.append(k)
            continue
        if k not in pub:
            missing.append(k)
            continue
        p = pub[k]
        pk = p.get("kpi") or {}
        dk = [m for m in sorted(set(r["kpi"]) | set(pk))
              if m not in IGNORE and not same(r["kpi"].get(m), pk.get(m), a.rtol)]
        if dk and "state" not in pk and "state" in r["kpi"]:
            # published record predates the v2 rule (v1.5): compare the KPIs it has; its "collapse" is the v1 verdict
            shared = [m for m in sorted(pk) if m not in IGNORE and m != "collapse" and not same(r["kpi"].get(m), pk[m], a.rtol)]
            if not shared and same(r["kpi"].get("collapse_v1"), pk.get("collapse"), 0.0):
                oldfmt.append((k, []))
                continue
        (diff if dk else ident).append((k, dk))
    # derived scores
    sdiff, schecked = [], 0
    for sp in ([] if a.no_scores else glob.glob(os.path.join(a.regenerated, "**", "scores.json"), recursive=True)):
        rel = os.path.relpath(sp, a.regenerated)
        pp = os.path.join(a.published, rel)
        if os.path.exists(pp):
            schecked += 1
            if not same(json.load(open(sp)), json.load(open(pp)), max(a.rtol, 1e-12)):
                sdiff.append(rel)
    lines = ["# Reproduction check", "",
             "| | count |", "|---|---|",
             "| run records regenerated | %d |" % len(new),
             "| identical to the published record (all KPIs%s) | %d |" % (", rtol %g" % a.rtol if a.rtol else ", exact", len(ident)),
             "| identical on every KPI of a v1-format published record (no v2 fields; its collapse = v1 verdict) | %d |" % len(oldfmt),
             "| different | %d |" % len(diff),
             "| no published record with that key (new seeds or cells) | %d |" % len(missing),
             "| run failed / no KPIs | %d |" % len(failed),
             "| scores.json files compared / different | %d / %d |" % (schecked, len(sdiff)), ""]
    if diff:
        lines += ["## Records that differ", "", "| scenario | submission | sim | profile | seed | KPIs |", "|---|---|---|---|---|---|"]
        lines += ["| %s | %s | %s | %s | %s | %s |" % (k + (", ".join(dk),)) for k, dk in diff[:200]]
    if failed:
        lines += ["", "## Failed runs", ""] + ["- %s" % (k,) for k in failed]
    if sdiff:
        lines += ["", "## scores.json that differ", ""] + ["- %s" % s for s in sdiff]
    rep = "\n".join(lines) + "\n"
    print(rep)
    if a.out:
        open(a.out, "w").write(rep)
        json.dump({"identical": len(ident), "identical_v1_format": len(oldfmt), "different": [list(k) + [dk] for k, dk in diff],
                   "missing": [list(k) for k in missing], "failed": [list(k) for k in failed],
                   "scores_different": sdiff, "scores_compared": schecked},
                  open(os.path.splitext(a.out)[0] + ".json", "w"), indent=1)
    sys.exit(0 if not diff and not failed and not sdiff else 1)


if __name__ == "__main__":
    main()
