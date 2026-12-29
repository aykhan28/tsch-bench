#!/usr/bin/env python3
"""Orchestra latencies over random node numberings (docs/NODE_NUMBERING.md, section "Random permutations").

Reads the Cooja records of benchmark/case_studies/{rb,sb,link}_hash_perm<k>/ (make_perm_variants.py,
run_cooja_variant.py --profiles R1_light --seeds 3) and the published default-hash records for the same seeds.

  python3 benchmark/case_studies/perm_analysis.py     # -> results/perm.{json,md}
"""
import itertools
import json
import os
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
SUBS = {"rb": "orchestra", "sb": "orchestra_sender", "link": "orchestra_link"}
NAME = {"rb": "RB", "sb": "SB", "link": "link-based"}
SEEDS = (3001, 3002, 3003)
PR = "R1_light"


def recs(path):
    if not os.path.exists(path):
        return []
    return [r for r in map(json.loads, open(path))
            if r["sim"] == "cooja" and r.get("kpi") and r["profile"] == PR and r["seed"] in SEEDS]


def cell(L):
    h = [r["kpi"] for r in L if r["kpi"]["state"] == "healthy"]
    return {"n": len(L), "healthy": len(h),
            "lat": float(np.median([k["lat_s"] for k in h])) if h else None,
            "pdr": float(np.median([k["pdr_offered"] for k in h])) if h else None,
            "dc": float(np.median([k["dc"] for k in h])) if h else None}


def key(c):
    # leaderboard key with PDR at 1% resolution (RANK_STABILITY.md): healthy share, PDR, latency
    return (-c["healthy"] / c["n"], -round(c["pdr"], 2), c["lat"])


def main():
    perms = json.load(open(os.path.join(HERE, "results", "perms.json")))["perms"]
    out = {"profile": PR, "seeds": SEEDS, "default": {}, "fixed": {}, "perm": {}}
    for s, sub in SUBS.items():
        out["default"][s] = cell(recs(os.path.join(BENCH, "results", "tree16_v3", sub, "runs.jsonl")))
        for h in ("reversed", "scrambled"):
            out["fixed"]["%s/%s" % (s, h)] = cell(recs(os.path.join(HERE, "results", "%s_hash_%s" % (s, h), "runs.jsonl")))
    orders = Counter()
    for k in sorted(perms, key=int):
        cs = {s: cell(recs(os.path.join(HERE, "results", "%s_hash_perm%s" % (s, k), "runs.jsonl"))) for s in SUBS}
        if any(c["n"] < len(SEEDS) or c["lat"] is None for c in cs.values()):
            continue
        o = " > ".join(NAME[s] for s in sorted(cs, key=lambda s: key(cs[s])))
        out["perm"][k] = {"cells": cs, "order": o}
        orders[o] += 1
    done = list(out["perm"])
    dist = {}
    for s in SUBS:
        v = [out["perm"][k]["cells"][s]["lat"] for k in done]
        if v:
            dist[s] = {"min": min(v), "median": float(np.median(v)), "max": max(v),
                       "default": out["default"][s]["lat"],
                       "default_rank_among_perms": int(sum(x < out["default"][s]["lat"] for x in v)) + 1}
    pair = {}
    for a, b in itertools.combinations(SUBS, 2):
        pair["%s<%s" % (a, b)] = sum(out["perm"][k]["cells"][a]["lat"] < out["perm"][k]["cells"][b]["lat"] for k in done)
    out.update({"n_perms": len(done), "dist": dist, "orders": dict(orders), "pairwise_faster": pair,
                "healthy_all": all(c["healthy"] == c["n"] for k in done for c in out["perm"][k]["cells"].values())})
    json.dump(out, open(os.path.join(HERE, "results", "perm.json"), "w"), indent=1)
    L = ["# Orchestra over random node numberings (tree16_v3, Cooja, %s, seeds %s)" % (PR, ", ".join(map(str, SEEDS))), "",
         "%d permutations; every run healthy: %s." % (len(done), out["healthy_all"]), "",
         "| Scheduler | default hash | min / median / max over permutations | default's rank (1 = fastest) |", "|---|---|---|---|"]
    for s, d in dist.items():
        L.append("| Orchestra %s | %.3f s | %.3f / %.3f / %.3f s | %d of %d |" % (
            NAME[s], d["default"], d["min"], d["median"], d["max"], d["default_rank_among_perms"], len(done) + 1))
    L += ["", "Order (leaderboard key, PDR at 1%) per permutation:", ""]
    L += ["- %s: %d of %d" % (o, n, len(done)) for o, n in orders.most_common()]
    L += ["", "Pairwise, number of permutations where the first is faster: " +
          ", ".join("%s %d" % (p, n) for p, n in pair.items())]
    open(os.path.join(HERE, "results", "perm.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
