#!/usr/bin/env python3
"""How much of the Orchestra results in Cooja is node numbering? (docs/NODE_NUMBERING.md)

Contiki-NG's Orchestra places cells by an address hash whose default is the last byte of the link-layer address, i.e.
the Cooja node id. The variants in benchmark/case_studies/{rb,sb,link}_hash_{reversed,scrambled}/ replace that hash:
reversed = 255 - id (slot order falls with depth in tree16), scrambled = 7 * id (a fixed permutation of the 17 slots).
This reads their Cooja records (run_cooja_variant.py) and the published Cooja records (default hash) and reports the
healthy medians and the leaderboard order under each hash.

  python3 benchmark/case_studies/numbering_analysis.py
"""
import json
import os

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
PROFILES = ["R1_light", "R2_mod", "R3_heavy"]
SUBS = {"rb": "orchestra", "sb": "orchestra_sender", "link": "orchestra_link"}
NAME = {"rb": "Orchestra RB", "sb": "Orchestra SB", "link": "Orchestra link-based", "minimal": "6TiSCH Minimal"}
HASHES = ["default", "reversed", "scrambled"]


def load(short, h):
    if h == "default":
        p = os.path.join(BENCH, "results", "tree16_v3", SUBS.get(short, short), "runs.jsonl")
    else:
        p = os.path.join(HERE, "results", "%s_hash_%s" % (short, h), "runs.jsonl")
    if not os.path.exists(p):
        return None
    return [r for r in map(json.loads, open(p)) if r["sim"] == "cooja" and r.get("kpi") and r["seed"] <= 3010]


def summary(L, pr):
    runs = [r["kpi"] for r in L if r["profile"] == pr]
    h = [k for k in runs if k["state"] == "healthy"]
    return {"n": len(runs), "k": len(runs) - len(h),
            "lat": float(np.median([k["lat_s"] for k in h])) if h else None,
            "dc": float(np.median([k["dc"] for k in h])) if h else None,
            "pdr": float(np.median([k["pdr_offered"] for k in h])) if h else None,
            "lat_all": [k["lat_s"] for k in h]}


def main():
    out = {"cells": {}, "order": {}}
    mini = load("minimal", "default")
    for pr in PROFILES:
        for h in HASHES:
            keys = {}
            for s in SUBS:
                L = load(s, h)
                if L is None:
                    continue
                c = summary(L, pr)
                out["cells"]["%s/%s/%s" % (s, h, pr)] = {k: v for k, v in c.items() if k != "lat_all"}
                if h != "default":
                    b = summary(load(s, "default"), pr)
                    out["cells"]["%s/%s/%s" % (s, h, pr)]["p_mwu_lat_vs_default"] = float(
                        stats.mannwhitneyu(c["lat_all"], b["lat_all"]).pvalue)
                pdr = round(min(c["pdr"], 1.0) / 0.01) * 0.01 if c["pdr"] else 0.0
                keys[s] = (c["k"] / c["n"], -pdr, c["lat"] or 1e9)
            m = summary(mini, pr)
            keys["minimal"] = (m["k"] / m["n"], -(round(min(m["pdr"], 1.0) / 0.01) * 0.01 if m["pdr"] else 0.0), m["lat"] or 1e9)
            if len(keys) == 4:
                out["order"]["%s/%s" % (h, pr)] = sorted(keys, key=lambda s: keys[s])
    json.dump(out, open(os.path.join(HERE, "results", "numbering.json"), "w"), indent=1)
    L = ["# Node numbering and Orchestra in Cooja (tree16_v3, seeds 3001-3010)", "",
         "Healthy median latency [s] (not healthy runs of 10) under each address hash:", "",
         "| Scheduler | Profile | default (id) | reversed (255 - id) | scrambled (7 id) |", "|---|---|---|---|---|"]
    for s in SUBS:
        for pr in PROFILES:
            row = []
            for h in HASHES:
                c = out["cells"].get("%s/%s/%s" % (s, h, pr))
                row.append("—" if not c else "%.3f (%d)%s" % (c["lat"], c["k"], "" if h == "default" else
                                                           ", p = %.2g" % c["p_mwu_lat_vs_default"]))
            L.append("| %s | %s | %s |" % (NAME[s], pr, " | ".join(row)))
    L += ["", "Order (leaderboard key with PDR at 1%; Minimal with its published default-hash runs):", "",
          "| Hash | Profile | order |", "|---|---|---|"]
    for k, v in out["order"].items():
        h, pr = k.split("/")
        L.append("| %s | %s | %s |" % (h, pr, " > ".join(NAME[s] for s in v)))
    open(os.path.join(HERE, "results", "numbering.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
