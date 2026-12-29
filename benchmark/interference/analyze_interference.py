#!/usr/bin/env python3
"""Score the foreign-traffic runs (run_interference.py) with the v2 rule and compare with the published runs.

  python3 benchmark/interference/analyze_interference.py

Inputs: benchmark/interference/results/runs.jsonl (rates > 0) and the published Cooja records of tree16_v3
(rate 0, benchmark/results/tree16_v3/<sub>/runs.jsonl). Outputs: benchmark/interference/results/{summary.json,
tables.md} and docs/figures/fig9_foreign_traffic.png.
"""
import json
import os

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
WS = os.path.dirname(BENCH)
OUT = os.path.join(HERE, "results")
NAMES = {"minimal": "6TiSCH Minimal", "orchestra": "Orchestra RB", "orchestra_sender": "Orchestra SB",
         "orchestra_link": "Orchestra link-based", "dedicated_static": "Static reference"}
FRAME_US = (90 + 2 + 6) * 32          # MAC frame + FCS + PHY header/preamble at 250 kbit/s
N_CH = 4


def jeffreys(k, n):
    lo = 0.0 if k == 0 else stats.beta.ppf(0.025, k + 0.5, n - k + 0.5)
    hi = 1.0 if k == n else stats.beta.ppf(0.975, k + 0.5, n - k + 0.5)
    return [float(lo), float(hi)]


def med(v):
    v = [x for x in v if x is not None and x == x]
    return float(np.median(v)) if v else None


def main():
    recs = [json.loads(line) for line in open(os.path.join(OUT, "runs.jsonl"))]
    rates = sorted({r["ifr_rate"] for r in recs})
    subs = [s for s in NAMES if any(r["submission"] == s for r in recs)]
    profiles = sorted({r["profile"] for r in recs})
    seeds = sorted({r["seed"] for r in recs})
    data = {}
    for s in subs:
        for r in map(json.loads, open(os.path.join(BENCH, "results", "tree16_v3", s, "runs.jsonl"))):
            if r["sim"] == "cooja" and r["profile"] in profiles and r["seed"] in seeds:
                data.setdefault((s, r["profile"], 0.0), []).append(r["kpi"])
    for r in recs:
        if r.get("kpi"):
            data.setdefault((r["submission"], r["profile"], r["ifr_rate"]), []).append(r["kpi"])
    failed = [(r["submission"], r["profile"], r["ifr_rate"], r["seed"]) for r in recs if not r.get("kpi")]
    rates = [0.0] + rates
    summ = {"rates_fps": rates, "channel_occupancy_per_channel": {str(x): x * FRAME_US * 1e-6 / N_CH for x in rates},
            "failed": failed, "cells": {}}
    for (s, pr, x), L in sorted(data.items()):
        k = sum(d["state"] != "healthy" for d in L)
        h = [d for d in L if d["state"] == "healthy"]
        base = data.get((s, pr, 0.0))
        kb = sum(d["state"] != "healthy" for d in base)
        c = {"n": len(L), "k": k, "k_nf": sum(d["state"] == "not_formed" for d in L), "p": k / len(L),
             "ci": jeffreys(k, len(L)),
             "p_fisher_vs_0": float(stats.fisher_exact([[k, len(L) - k], [kb, len(base) - kb]])[1]),
             "healthy": {m: med([d[m] for d in h]) for m in ("pdr_offered", "lat_s", "dc", "ctrl_rate")},
             "all": {m: med([d[m] for d in L]) for m in ("pdr_offered", "lat_s", "dc", "participation")}}
        hb = [d for d in base if d["state"] == "healthy"]
        if len(h) >= 3 and len(hb) >= 3 and x > 0:
            c["p_mwu_lat_vs_0"] = float(stats.mannwhitneyu([d["lat_s"] for d in h], [d["lat_s"] for d in hb]).pvalue)
        summ["cells"]["%s/%s/%g" % (s, pr, x)] = c
    # ranking per rate (leaderboard key, PDR exact and at 1%)
    summ["ranking"] = {}
    for pr in profiles:
        for x in rates:
            for res in (0, 0.01):
                keys = {}
                for s in subs:
                    if NAMES[s].startswith("Static"):
                        continue
                    c = summ["cells"]["%s/%s/%g" % (s, pr, x)]
                    pdr = c["healthy"]["pdr_offered"] or 0.0
                    if res:
                        pdr = round(min(pdr, 1.0) / res) * res
                    keys[s] = (c["p"], -pdr, c["healthy"]["lat_s"] or 1e9)
                order = sorted(keys, key=lambda s: keys[s])
                summ["ranking"]["%s/%g/%s" % (pr, x, "pdr1pct" if res else "exact")] = order
    json.dump(summ, open(os.path.join(OUT, "summary.json"), "w"), indent=1)

    L = ["# Foreign 802.15.4 traffic in Cooja (tree16_v3, v2 rule)", "",
         "One interferer of PAN 0xb56d at the centroid of the network, Poisson frames of 90 B on the four TSCH channels, no "
         "CCA. Rate 0 = published benchmark runs. Seeds %d-%d. Failed runs: %d." % (seeds[0], seeds[-1], len(failed)), "",
         "Airtime per channel: " + ", ".join("%g fps -> %.1f%%" % (x, 100 * summ["channel_occupancy_per_channel"][str(x)]) for x in rates), "",
         "## Table F-1: not healthy runs (k/n, Jeffreys 95%), healthy median latency [s], healthy median DC [%]", "",
         "| Scheduler | Profile | " + " | ".join("%g fps" % x for x in rates) + " |", "|---|---|" + "---|" * len(rates)]
    for s in subs:
        for pr in profiles:
            row = []
            for x in rates:
                c = summ["cells"]["%s/%s/%g" % (s, pr, x)]
                lat, dc = c["healthy"]["lat_s"], c["healthy"]["dc"]
                row.append("%d/%d%s, %s s, %s%%" % (c["k"], c["n"], " (%d nf)" % c["k_nf"] if c["k_nf"] else "",
                                                     "%.2f" % lat if lat else "—", "%.2f" % (100 * dc) if dc else "—"))
            L.append("| %s | %s | %s |" % (NAMES[s], pr, " | ".join(row)))
    L += ["", "## Table F-2: Cooja order (leaderboard key) per rate", "",
          "| Profile | Rate | order, exact PDR | order, PDR at 1% |", "|---|---|---|---|"]
    for pr in profiles:
        for x in rates:
            L.append("| %s | %g fps | %s | %s |" % (pr, x, " > ".join(NAMES[s] for s in summ["ranking"]["%s/%g/exact" % (pr, x)]),
                                                 " > ".join(NAMES[s] for s in summ["ranking"]["%s/%g/pdr1pct" % (pr, x)])))
    L += ["", "## Table F-3: change against rate 0 (Fisher p on not-healthy counts; Mann-Whitney p on healthy latency)", "",
          "| Scheduler | Profile | " + " | ".join("%g fps" % x for x in rates[1:]) + " |", "|---|---|" + "---|" * (len(rates) - 1)]
    for s in subs:
        for pr in profiles:
            row = []
            for x in rates[1:]:
                c = summ["cells"]["%s/%s/%g" % (s, pr, x)]
                b = summ["cells"]["%s/%s/0" % (s, pr)]
                lr = (c["healthy"]["lat_s"] / b["healthy"]["lat_s"]) if (c["healthy"]["lat_s"] and b["healthy"]["lat_s"]) else None
                row.append("p_k %.2g; lat x%s (p %s)" % (c["p_fisher_vs_0"], "%.2f" % lr if lr else "—",
                                                          "%.2g" % c["p_mwu_lat_vs_0"] if "p_mwu_lat_vs_0" in c else "—"))
            L.append("| %s | %s | %s |" % (NAMES[s], pr, " | ".join(row)))
    open(os.path.join(OUT, "tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, len(profiles), figsize=(5 * len(profiles), 6.5), squeeze=False)
    xs = np.arange(len(rates))
    for j, pr in enumerate(profiles):
        for s in subs:
            p = [summ["cells"]["%s/%s/%g" % (s, pr, x)]["p"] for x in rates]
            lat = [summ["cells"]["%s/%s/%g" % (s, pr, x)]["healthy"]["lat_s"] or np.nan for x in rates]
            ax[0][j].plot(xs, p, marker="o", label=NAMES[s])
            ax[1][j].plot(xs, lat, marker="o", label=NAMES[s])
        ax[0][j].set_title("tree16_v3 / %s" % pr)
        ax[0][j].set_ylabel("P(not healthy), Cooja")
        ax[1][j].set_ylabel("healthy median latency [s]")
        ax[1][j].set_yscale("log")
        for a in (ax[0][j], ax[1][j]):
            a.set_xticks(xs)
            a.set_xticklabels(["%g" % x for x in rates])
            a.grid(alpha=0.3)
        ax[1][j].set_xlabel("foreign frames per second (one interferer, 4 channels)")
    ax[0][0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(WS, "docs", "figures", "fig9_foreign_traffic.png"), dpi=200)


if __name__ == "__main__":
    main()
