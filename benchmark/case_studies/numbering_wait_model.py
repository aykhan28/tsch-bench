#!/usr/bin/env python3
"""Expected per-relay-hop wait of Orchestra RB/SB under a node numbering (docs/NODE_NUMBERING_DISTRIBUTION.md).

A slot of the 17-slot unicast slotframe belongs to hash(id) mod 17. RB: a relay receives in its own cell and forwards
in its parent's cell, waiting (h(parent) - h(relay)) mod 17 slots. SB: a relay receives in its child's cell and
forwards in its own, waiting (h(relay) - h(child)) mod 17 slots (0 counted as 17: the next occurrence). Parents are not
logged per run, so every node at min_hops - 1 within the 50 m UDGM range counts as a candidate parent, with equal
weight. The model is used only to check the mechanism against the measured latencies; it fits nothing.

  python3 benchmark/case_studies/numbering_wait_model.py     # -> results/numbering_wait_model.json
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
L = 17


def topo():
    d = json.load(open(os.path.join(REPO, "experiments", "pilot_v3_3sim", "topology_16n.json")))
    n = {x["cooja_id"]: x for x in d["nodes"]}
    par = {}
    for i, x in n.items():
        if x["min_hops"] == 0:
            continue
        par[i] = [j for j, y in n.items() if y["min_hops"] == x["min_hops"] - 1
                  and math.hypot(x["x"] - y["x"], x["y"] - y["y"]) <= 50.0 + 1e-9]
    return n, par


def w(a, b):
    d = (a - b) % L
    return d if d else L


def paths(par, i):
    """All upward paths from i to the root over candidate parents, with equal-weight probabilities."""
    if i not in par:
        return [([i], 1.0)]
    out = []
    for p in par[i]:
        for path, pr in paths(par, p):
            out.append(([i] + path, pr / len(par[i])))
    return out


def model(h):
    n, par = topo()
    rb, sb = [], []
    for src in par:
        for path, pr in paths(par, src):
            for k in range(1, len(path) - 1):          # relay hops: path[k] is a relay
                child, relay, parent = path[k - 1], path[k], path[k + 1]
                rb.append((pr, w(h(parent), h(relay))))
                sb.append((pr, w(h(relay), h(child))))
    avg = lambda v: float(sum(p * x for p, x in v) / sum(p for p, _ in v))
    return {"rb": avg(rb), "sb": avg(sb)}


def main():
    perms = json.load(open(os.path.join(HERE, "results", "perms.json")))["perms"]
    out = {"default": model(lambda i: i), "reversed": model(lambda i: 255 - i), "scrambled": model(lambda i: 7 * i)}
    for k, p in perms.items():
        out["perm%s" % k] = model(lambda i, p=p: p[i - 1])
    json.dump(out, open(os.path.join(HERE, "results", "numbering_wait_model.json"), "w"), indent=1)
    for k, v in out.items():
        print(k, "RB %.1f  SB %.1f slots/relay hop" % (v["rb"], v["sb"]))


if __name__ == "__main__":
    main()
