#!/usr/bin/env python3
"""Orchestra over random node numberings (docs/NODE_NUMBERING_DISTRIBUTION.md).

Reads the Cooja records of benchmark/case_studies/{rb,sb,link}_hash_perm<k>/ (make_perm_variants.py, then
run_cooja_variant.py --profiles <P> --seeds 3) and the published default-hash records for the same seeds, and reports
per profile the distribution over numberings of the healthy median latency and DC, where the published numbering
falls in it, and how often each order of the three Orchestra variants occurs.

  python3 benchmark/case_studies/perm_analysis.py [--fig docs/figures/fig10_node_numbering.png]
      -> benchmark/case_studies/results/perm.{json,md}
"""
import argparse
import itertools
import json
import os
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
REPO = os.path.dirname(BENCH)
SUBS = {"rb": "orchestra", "sb": "orchestra_sender", "link": "orchestra_link"}
NAME = {"rb": "RB", "sb": "SB", "link": "link-based"}
PROFILES = ["R1_light", "R2_mod", "R3_heavy"]
SEEDS = (3001, 3002, 3003)


def recs(path, pr):
    if not os.path.exists(path):
        return []
    return [r for r in map(json.loads, open(path))
            if r["sim"] == "cooja" and r.get("kpi") and r["profile"] == pr and r["seed"] in SEEDS]


def cell(L):
    h = [r["kpi"] for r in L if r["kpi"]["state"] == "healthy"]
    return {"n": len(L), "healthy": len(h),
            "lat": float(np.median([k["lat_s"] for k in h])) if h else None,
            "pdr": float(np.median([k["pdr_offered"] for k in h])) if h else None,
            "dc": float(np.median([k["dc"] for k in h])) if h else None,
            "states": dict(Counter(r["kpi"]["state"] for r in L))}


def key(c):
    # leaderboard key with PDR at 1% resolution (RANK_STABILITY.md): healthy share, PDR, latency
    return (-c["healthy"] / c["n"], -round(c["pdr"], 2), c["lat"])


def q(v, p):
    return float(np.percentile(v, p))


def profile(pr, perms):
    out = {"default": {}, "fixed": {}, "perm": {}}
    for s, sub in SUBS.items():
        out["default"][s] = cell(recs(os.path.join(BENCH, "results", "tree16_v3", sub, "runs.jsonl"), pr))
        for h in ("reversed", "scrambled"):
            out["fixed"]["%s/%s" % (s, h)] = cell(recs(os.path.join(HERE, "results", "%s_hash_%s" % (s, h), "runs.jsonl"), pr))
    mini = cell(recs(os.path.join(BENCH, "results", "tree16_v3", "minimal", "runs.jsonl"), pr))
    out["minimal"] = mini
    orders = Counter()
    for k in sorted(perms, key=int):
        cs = {s: cell(recs(os.path.join(HERE, "results", "%s_hash_perm%s" % (s, k), "runs.jsonl"), pr)) for s in SUBS}
        if any(c["n"] < len(SEEDS) or c["lat"] is None for c in cs.values()):
            continue
        o = " > ".join(NAME[s] for s in sorted(cs, key=lambda s: key(cs[s])))
        out["perm"][k] = {"cells": cs, "order": o}
        orders[o] += 1
    done = list(out["perm"])
    dist = {}
    for s in SUBS:
        lat = [out["perm"][k]["cells"][s]["lat"] for k in done]
        dc = [out["perm"][k]["cells"][s]["dc"] for k in done]
        if not lat:
            continue
        d0 = out["default"][s]
        dist[s] = {"lat": {"min": min(lat), "p10": q(lat, 10), "median": q(lat, 50), "p90": q(lat, 90), "max": max(lat)},
                   "dc": {"min": min(dc), "median": q(dc, 50), "max": max(dc)},
                   "default_lat": d0["lat"], "default_dc": d0["dc"],
                   "n_perm_faster_than_default": int(sum(x < d0["lat"] for x in lat)),
                   "default_over_median": d0["lat"] / q(lat, 50)}
    pair = {}
    for a, b in itertools.permutations(SUBS, 2):
        pair["%s<%s" % (a, b)] = int(sum(out["perm"][k]["cells"][a]["lat"] < out["perm"][k]["cells"][b]["lat"] for k in done))
    unhealthy = [(k, s, c["states"]) for k in done for s, c in out["perm"][k]["cells"].items() if c["healthy"] < c["n"]]
    out.update({"n_perms": len(done), "dist": dist, "orders": dict(orders), "pairwise_faster": pair,
                "n_runs": sum(c["n"] for k in done for c in out["perm"][k]["cells"].values()),
                "unhealthy": unhealthy})
    return out


def model_check(res):
    """Spearman / linear fit of measured latency against the parameter-free wait model (numbering_wait_model.py)."""
    from scipy import stats
    mp = os.path.join(HERE, "results", "numbering_wait_model.json")
    if not os.path.exists(mp):
        return {}
    m = json.load(open(mp))
    out = {}
    for pr in PROFILES:
        R = res[pr]
        if not R["n_perms"]:
            continue
        for s in ("rb", "sb"):
            pts = [(m["perm" + k][s], R["perm"][k]["cells"][s]["lat"]) for k in R["perm"]]
            pts += [(m["default"][s], R["default"][s]["lat"])]
            pts += [(m[h][s], R["fixed"]["%s/%s" % (s, h)]["lat"]) for h in ("reversed", "scrambled")
                    if R["fixed"]["%s/%s" % (s, h)]["lat"] is not None]
            x, y = zip(*pts)
            lr = stats.linregress(x, y)
            out["%s/%s" % (pr, s)] = {"n": len(pts), "spearman": float(stats.spearmanr(x, y).correlation),
                                       "slope_s_per_slot": float(lr.slope), "r2": float(lr.rvalue ** 2), "points": pts}
    return out


def figure(res, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    prs = [p for p in PROFILES if res[p]["n_perms"]]
    fig, axes = plt.subplots(1, len(prs) + 1, figsize=(3.4 * (len(prs) + 1), 3.4), squeeze=False)
    col = {"rb": "#1f77b4", "sb": "#2ca02c", "link": "#9467bd"}
    for ax, pr in zip(axes[0], prs):
        R = res[pr]
        for i, s in enumerate(SUBS):
            v = [R["perm"][k]["cells"][s]["lat"] for k in R["perm"]]
            x = i + (np.random.RandomState(i).rand(len(v)) - 0.5) * 0.25
            ax.scatter(x, v, s=14, color=col[s], alpha=0.7, label="random numbering" if i == 0 else None)
            ax.hlines(np.median(v), i - 0.3, i + 0.3, color=col[s], lw=2)
            ax.scatter([i], [R["default"][s]["lat"]], marker="D", s=46, color="#d62728", zorder=5,
                       label="published numbering" if i == 0 else None)
        ax.set_xticks(range(len(SUBS)))
        ax.set_xticklabels(["Orchestra\n" + NAME[s] for s in SUBS], fontsize=8)
        ax.set_title("%s (%d numberings)" % (pr, R["n_perms"]), fontsize=9)
        ax.grid(axis="y", alpha=0.3)
    lo = min(a.get_ylim()[0] for a in axes[0][:len(prs)])
    hi = max(a.get_ylim()[1] for a in axes[0][:len(prs)])
    for a in axes[0][:len(prs)]:
        a.set_ylim(lo, hi)
    ax = axes[0][len(prs)]
    mc = res.get("model_check", {})
    for s in ("rb", "sb"):
        c = mc.get("R1_light/%s" % s)
        if c:
            x, y = zip(*c["points"])
            ax.scatter(x, y, s=14, color=col[s], label="Orchestra %s (Spearman %.2f)" % (NAME[s], c["spearman"]))
    ax.set_xlabel("model wait per relay hop (slots)")
    ax.set_title("R1_light: latency vs. numbering model", fontsize=9)
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
    axes[0][0].set_ylabel("healthy median latency (s)")
    axes[0][0].legend(fontsize=7, loc="upper right")
    fig.suptitle("tree16_v3, Cooja: Orchestra latency over random node numberings (3 seeds each)", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=160)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fig", default=os.path.join(REPO, "docs", "figures", "fig10_node_numbering.png"))
    a = ap.parse_args()
    perms = json.load(open(os.path.join(HERE, "results", "perms.json")))["perms"]
    res = {"seeds": SEEDS}
    for pr in PROFILES:
        res[pr] = profile(pr, perms)
    res["model_check"] = model_check(res)
    json.dump(res, open(os.path.join(HERE, "results", "perm.json"), "w"), indent=1)
    L = ["# Orchestra over random node numberings (tree16_v3, Cooja, seeds %s per numbering)" % ", ".join(map(str, SEEDS)), ""]
    for pr in PROFILES:
        R = res[pr]
        if not R["n_perms"]:
            continue
        L += ["## %s: %d numberings, %d runs, %d cells with an unhealthy run" % (pr, R["n_perms"], R["n_runs"], len(R["unhealthy"])), "",
              "| Scheduler | published | median [p10, p90] over numberings | min–max | numberings faster than published | DC published / range |",
              "|---|---|---|---|---|---|"]
        for s, d in R["dist"].items():
            L.append("| Orchestra %s | %.3f s | %.3f [%.3f, %.3f] s | %.3f–%.3f s | %d of %d | %.2f%% / %.2f–%.2f%% |" % (
                NAME[s], d["default_lat"], d["lat"]["median"], d["lat"]["p10"], d["lat"]["p90"], d["lat"]["min"],
                d["lat"]["max"], d["n_perm_faster_than_default"], R["n_perms"], 100 * d["default_dc"],
                100 * d["dc"]["min"], 100 * d["dc"]["max"]))
        L += ["", "Order (leaderboard key, PDR at 1%%; published: %s): " % " > ".join(
            NAME[s] for s in sorted(R["default"], key=lambda s: key(R["default"][s]))) +
            "; ".join("%s %d" % (o, n) for o, n in Counter(R["orders"]).most_common()), "",
            "Faster in how many numberings: " + ", ".join("%s %d" % (p, n) for p, n in R["pairwise_faster"].items()), ""]
        if R["unhealthy"]:
            L += ["Unhealthy: " + "; ".join("perm %s %s %s" % u for u in R["unhealthy"]), ""]
    if res["model_check"]:
        L += ["## Mechanism check: measured latency vs. the parameter-free wait model", "",
              "| Profile / scheduler | points | Spearman | slope (s per slot) | R² |", "|---|---|---|---|---|"]
        L += ["| %s | %d | %.2f | %.4f | %.2f |" % (k, c["n"], c["spearman"], c["slope_s_per_slot"], c["r2"])
              for k, c in res["model_check"].items()]
        L.append("")
    open(os.path.join(HERE, "results", "perm.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    figure(res, a.fig)


if __name__ == "__main__":
    main()
