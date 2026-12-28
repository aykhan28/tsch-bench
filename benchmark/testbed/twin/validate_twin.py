#!/usr/bin/env python3
"""Compare a testbed run with Cooja twin runs on statistics the calibration did not fit.  [PROPOSED]

  python3 benchmark/testbed/twin/validate_twin.py <testbed_run_dir> <twin_run_dir> [<twin_run_dir> ...] [--json out]

All run directories are in the Cooja log format (testbed: to_cooja_log.py). Per node: share of the run associated,
packets delivered to the root in the KPI window, mean hop count of delivered packets; per link with enough
attempts: unicast ACK success; per run: the v2 KPIs (pdr_offered, latency, formed, state) through harness/kpi.py
with the tree16_v3 parser (the same call as score_testbed.py). Twin values are medians (and 10-90 % ranges) over the
seeds. The fitted statistic (broadcast reception share) is reported too, as the fit residual.
"""
import argparse
import json
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(WS, "benchmark"))
sys.path.insert(0, HERE)
import link_stats                     # noqa: E402
from harness.kpi import run_kpis      # noqa: E402

WIN = (600.0, 1770.0)


def q(v, a):
    v = sorted(v)
    if not v:
        return None
    i = (len(v) - 1) * a
    lo = int(i)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (i - lo)


def node_stats(run):
    s = link_stats.parse(run)
    w = link_stats.parse(run, *WIN)
    out = {}
    for n in s["nodes"]:
        h = w["hops"].get(str(n), [])
        out[n] = {"synced": s["synced"].get(str(n), 0.0), "delivered": len(h), "hops": st.mean(h) if h else None}
    uc = {k: v for k, v in s["uc"].items()}
    return out, uc, s


def kpis(run, profile):
    sc = json.load(open(os.path.join(WS, "benchmark", "scenarios", "tree16_v3.json")))
    k = run_kpis(sc, "cooja", run, profile)
    return {x: k.get(x) for x in ("pdr_offered", "lat_s", "formed", "participation", "dc", "state")} if k else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("testbed")
    ap.add_argument("twin", nargs="+")
    ap.add_argument("--profile", default="R1_light")
    ap.add_argument("--json")
    a = ap.parse_args()
    tbn, tbu, _ = node_stats(a.testbed)
    tw = [node_stats(r) for r in a.twin]
    res = {"nodes": {}, "links": {}, "kpi": {}}
    print("node  synced tb/twin   delivered tb / twin med [p10-p90]   hops tb/twin")
    for n in sorted(tbn):
        sy = [t[0][n]["synced"] for t in tw if n in t[0]]
        de = [t[0][n]["delivered"] for t in tw if n in t[0]]
        ho = [t[0][n]["hops"] for t in tw if n in t[0] and t[0][n]["hops"]]
        r = {"testbed": tbn[n], "twin": {"synced": st.median(sy), "delivered_med": st.median(de),
                                          "delivered_p10": q(de, .1), "delivered_p90": q(de, .9),
                                          "hops_med": st.median(ho) if ho else None, "n_runs_delivering": len(ho)}}
        res["nodes"][n] = r
        print("%3d   %.2f / %.2f      %4d / %5.1f [%4.1f-%4.1f]      %s / %s" % (
            n, tbn[n]["synced"], r["twin"]["synced"], tbn[n]["delivered"], r["twin"]["delivered_med"],
            r["twin"]["delivered_p10"], r["twin"]["delivered_p90"],
            "%.2f" % tbn[n]["hops"] if tbn[n]["hops"] else "-", "%.2f" % r["twin"]["hops_med"] if r["twin"]["hops_med"] else "-"))
    pool = {}
    for t in tw:
        for k, (ok, n) in t[1].items():
            p = pool.setdefault(k, [0, 0])
            p[0] += ok
            p[1] += n
    pairs = []
    for k, (ok, n) in tbu.items():
        if n >= 30 and k in pool and pool[k][1] >= 30:
            pairs.append((k, ok / n, pool[k][0] / pool[k][1], n))
    diff = [b - a_ for _, a_, b, _ in pairs]
    res["links"] = {"pairs": [{"link": k, "testbed": round(x, 3), "twin": round(y, 3), "attempts_tb": n} for k, x, y, n in pairs],
                    "mae": st.mean(abs(d) for d in diff) if diff else None, "bias": st.mean(diff) if diff else None,
                    "spearman": None}
    if len(pairs) >= 3:
        from scipy.stats import spearmanr
        res["links"]["spearman"] = spearmanr([x for _, x, _, _ in pairs], [y for _, _, y, _ in pairs]).correlation
    print("unicast ACK success, %d links with >= 30 attempts in both: MAE %.3f bias %+.3f Spearman %.2f" % (
        len(pairs), res["links"]["mae"], res["links"]["bias"], res["links"]["spearman"]))
    tk = kpis(a.testbed, a.profile)
    twk = [kpis(r, a.profile) for r in a.twin]
    twk = [k for k in twk if k]
    res["kpi"] = {"testbed": tk, "twin": twk}
    states = {}
    for k in twk:
        states[k["state"]] = states.get(k["state"], 0) + 1
    print("KPI testbed: %s" % tk)
    for x in ("pdr_offered", "lat_s", "formed", "participation", "dc"):
        v = [k[x] for k in twk if k[x] is not None]
        print("KPI twin %-13s med %.3f [%.3f-%.3f]" % (x, st.median(v), q(v, .1), q(v, .9)))
    print("twin states:", states)
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
