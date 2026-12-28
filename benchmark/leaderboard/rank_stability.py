#!/usr/bin/env python3
"""How stable is the leaderboard ranking, and which differences between schedulers are real?
(docs/RANK_STABILITY.md)

The leaderboard ranks schedulers per (scenario, profile) on Cooja with a lexicographic key: P_collapse, then the
healthy-mode median PDR against the offered load, then the healthy-mode median latency (build_leaderboard.py). With
5-10 seeds per cell several of these differences are small. This script answers three questions per cell:

  1. Rank stability: resample the seeds of every scheduler (bootstrap, B = 2000) and recompute the key; report how
     often each scheduler gets each rank, and how often the published order comes out exactly.
  2. Pairwise evidence: for every pair of ranked schedulers, Fisher's exact test on P_collapse (k/n) and two-sided
     Mann-Whitney U on the healthy-mode PDR (offered) and latency; Holm correction over all tests of a cell; plus the
     Hodges-Lehmann shift of latency with a 95% bootstrap interval.
  3. Which key component decides each adjacent pair in the published order (collapse, PDR, or latency).

  python3 benchmark/leaderboard/rank_stability.py [--results benchmark/results] [--scenarios tree16_v3 ...] \
      [--out benchmark/leaderboard/rank_stability]

Only the Cooja records are used, as for the leaderboard. Reference submissions (static schedule) are not ranked.
"""
import argparse
import glob
import itertools
import json
import os

import numpy as np
from scipy import stats

BENCH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
B = 2000


def load(results, scenarios):
    cells = {}
    for p in sorted(glob.glob(os.path.join(results, "*", "*", "runs.jsonl"))):
        sc, sub = p.split(os.sep)[-3:-1]
        if scenarios and sc not in scenarios:
            continue
        subj = json.load(open(os.path.join(BENCH, "submissions", sub, "submission.json")))
        if subj.get("reference"):
            continue
        for line in open(p):
            r = json.loads(line)
            if r["sim"] == "cooja" and r.get("kpi"):
                cells.setdefault((sc, r["profile"]), {}).setdefault(sub, []).append(restate(r["kpi"]))
    return cells


THETA = None   # --theta: recompute the v2 state with this PDR-against-offered threshold (None = as recorded)
RES = 0.0   # --pdr-resolution: PDR (capped at 1) rounded to this step (0 = as published)


def restate(k):
    if THETA is None:
        return k
    lat = k["lat_s"]
    st = ("not_formed" if k["formed"] < 0.8 else "collapsed" if (k["pdr_offered"] < THETA or lat is None or lat != lat or lat > 10.0)
          else "healthy")
    return dict(k, state=st)


def key(runs):
    n = len(runs)
    h = [r for r in runs if r["state"] == "healthy"]
    p = sum(r["state"] != "healthy" for r in runs) / n
    pdr = float(np.median([r["pdr_offered"] for r in h])) if h else 0.0
    lat = float(np.median([r["lat_s"] for r in h])) if h else 1e9
    if RES:
        pdr = round(min(pdr, 1.0) / RES) * RES
    return (p, -pdr, lat)


def ranks(keys):
    subs = sorted(keys, key=lambda s: keys[s])
    return {s: 1 + next(j for j, q in enumerate(subs) if keys[q] == keys[s]) for s in subs}


def hl_shift(x, y, rng):
    d = np.subtract.outer(np.asarray(x), np.asarray(y)).ravel()
    est = float(np.median(d))
    bs = []
    for _ in range(1000):
        xs, ys = rng.choice(x, len(x)), rng.choice(y, len(y))
        bs.append(np.median(np.subtract.outer(xs, ys)))
    return est, [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]


def holm(ps):
    order = np.argsort(ps)
    adj = np.empty(len(ps))
    run = 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (len(ps) - i) * ps[j]))
        adj[j] = run
    return adj


def analyse(cell, rng):
    subs = sorted(cell)
    pub_keys = {s: key(cell[s]) for s in subs}
    pub = ranks(pub_keys)
    counts = {s: np.zeros(len(subs), int) for s in subs}
    same = 0
    for _ in range(B):
        k = {s: key([cell[s][i] for i in rng.integers(0, len(cell[s]), len(cell[s]))]) for s in subs}
        r = ranks(k)
        same += all(r[s] == pub[s] for s in subs)
        for s in subs:
            counts[s][r[s] - 1] += 1
    tests = []
    for a, b in itertools.combinations(subs, 2):
        A, Bv = cell[a], cell[b]
        ka, kb = sum(r["state"] != "healthy" for r in A), sum(r["state"] != "healthy" for r in Bv)
        t = {"a": a, "b": b, "k": [ka, len(A), kb, len(Bv)],
             "p_fisher": float(stats.fisher_exact([[ka, len(A) - ka], [kb, len(Bv) - kb]])[1])}
        ha = [r for r in A if r["state"] == "healthy"]
        hb = [r for r in Bv if r["state"] == "healthy"]
        for m in ("pdr_offered", "lat_s"):
            if len(ha) >= 3 and len(hb) >= 3:
                x, y = [r[m] for r in ha], [r[m] for r in hb]
                t["p_mwu_" + m] = float(stats.mannwhitneyu(x, y, alternative="two-sided").pvalue)
                t["hl_" + m] = hl_shift(x, y, rng)
            else:
                t["p_mwu_" + m] = None
        tests.append(t)
    flat = [(i, f) for i, t in enumerate(tests) for f in ("p_fisher", "p_mwu_pdr_offered", "p_mwu_lat_s") if t[f] is not None]
    adj = holm(np.array([tests[i][f] for i, f in flat])) if flat else []
    for (i, f), v in zip(flat, adj):
        tests[i][f + "_holm"] = float(v)
    order = sorted(subs, key=lambda s: pub_keys[s])
    decide = []
    for a, b in zip(order, order[1:]):
        ka, kb = pub_keys[a], pub_keys[b]
        comp = "tie" if ka == kb else ("collapse" if ka[0] != kb[0] else ("pdr_offered" if ka[1] != kb[1] else "latency"))
        decide.append({"better": a, "worse": b, "decided_by": comp,
                       "values": {"p": [ka[0], kb[0]], "pdr_offered": [-ka[1], -kb[1]], "lat_s": [ka[2], kb[2]]}})
    return {"n": {s: len(cell[s]) for s in subs}, "published_rank": pub,
            "rank_prob": {s: [float(c / B) for c in counts[s]] for s in subs},
            "p_same_order": same / B, "pairwise": tests, "adjacent": decide}


def write_md(res, out, tag=""):
    L = ["# Leaderboard rank stability (Cooja, seed bootstrap B = %d%s%s)" % (B, ", healthy PDR compared at %g" % RES if RES else ", key as published", ", theta = %g" % THETA if THETA is not None else ""), ""]
    for cell, r in res.items():
        subs = sorted(r["published_rank"], key=lambda s: r["published_rank"][s])
        L += ["## %s" % cell, "",
              "Seeds per scheduler: %s. Probability that a seed resample gives exactly the order of the full data: **%.2f**." % (
                  ", ".join("%s %d" % (s, r["n"][s]) for s in subs), r["p_same_order"]), "",
              "| Scheduler | Rank (all seeds) | " + " | ".join("P(rank %d)" % (i + 1) for i in range(len(subs))) + " |",
              "|---|---|" + "---|" * len(subs)]
        for s in subs:
            L.append("| %s | %d | %s |" % (s, r["published_rank"][s], " | ".join("%.2f" % v for v in r["rank_prob"][s])))
        L += ["", "| Adjacent pair (better > worse) | decided by | values (better / worse) | Holm p for that component |",
              "|---|---|---|---|"]
        for d in r["adjacent"]:
            t = next(t for t in r["pairwise"] if {t["a"], t["b"]} == {d["better"], d["worse"]})
            f = {"collapse": "p_fisher_holm", "pdr_offered": "p_mwu_pdr_offered_holm", "latency": "p_mwu_lat_s_holm"}.get(d["decided_by"])
            v = d["values"]
            val = {"collapse": "P %.2f / %.2f" % tuple(v["p"]), "pdr_offered": "PDR %.4f / %.4f" % tuple(v["pdr_offered"]),
                   "latency": "lat %.3f / %.3f s" % tuple(v["lat_s"]), "tie": "identical key"}[d["decided_by"]]
            pv = t.get(f) if f else None
            L.append("| %s > %s | %s | %s | %s |" % (d["better"], d["worse"], d["decided_by"], val,
                                                    "—" if pv is None else "%.3g" % pv))
        L += [""]
    open(os.path.join(out, "rank_stability%s.md" % tag), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(BENCH, "results"))
    ap.add_argument("--scenarios", nargs="*")
    ap.add_argument("--out", default=os.path.join(BENCH, "leaderboard", "rank_stability"))
    ap.add_argument("--tag", default="")
    ap.add_argument("--theta", type=float, help="PDR-against-offered threshold of the v2 rule (default: recorded states, 0.90)")
    ap.add_argument("--pdr-resolution", type=float, default=0.0,
                    help="compare healthy PDR (offered) only at this resolution, e.g. 0.01 (default: exact, as published)")
    a = ap.parse_args()
    global RES
    RES = a.pdr_resolution
    global THETA
    THETA = a.theta
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(20261229)
    cells = load(a.results, a.scenarios)
    res = {"%s/%s" % k: analyse(v, rng) for k, v in sorted(cells.items())}
    json.dump(res, open(os.path.join(a.out, "rank_stability%s.json" % a.tag), "w"), indent=1)
    write_md(res, a.out, a.tag)


if __name__ == "__main__":
    main()
